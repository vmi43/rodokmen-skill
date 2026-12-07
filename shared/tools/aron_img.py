#!/usr/bin/env python3
"""Stažení snímku matriky z portálu ARON (SOA Zámrsk, aron.vychodoceskearchivy.cz).

Použití:
  aron_img.py <apu_id> <snimek> [uroven] [vystup.jpg] [x0,y0,x1,y1]
      uroven: 0 = plné rozlišení, 1 = polovina (výchozí), 2 = čtvrtina
      x0,y0,x1,y1: jen výřez (zlomky 0..1 celé stránky)
      Stahuje celý sken jedním požadavkem (jako tlačítko „stáhnout“ v ARONu) a výřez i zmenšení dělá z disku;
      sken se uloží do sdílené mezipaměti (tools/cache.py), další výřezy téže stránky už na archiv nejdou.
      Když sken nejde stáhnout, vezme dlaždice (pomalejší, desítky požadavků).
  aron_img.py <apu_id> info          -> název svazku a počet snímků
  aron_img.py <apu_id> link <n>      -> trvalý odkaz na snímek n v prohlížeči ARON (pole "odkaz" v zaznamy.json)
  aron_img.py <apu_id> rozsah <od-do> [uroven] [slozka]
                                     -> stáhne snímky od–do po jednom do složky (výchozí pracovni/aron_<apu8>/ jako s<n>.jpg);
                                        hotové přeskočí, soubor vzniká jako .part a přejmenuje se až po stažení, řádek
                                        OK/SELHALO u každého snímku, po 3 selháních za sebou skončí a vypíše, co chybí
  aron_img.py <apu_id> svazek        -> zapíše svazek do data/svazky.json (klíč = prvních 8 znaků apu_id)
  aron_img.py opravit-odkazy [--zapsat]
                                     -> odkazy v data/zaznamy.json z verzí do 0.9.9 vedly na první snímek knihy
                                        (soubor PUBLISHED místo TILE); vypíše, které opraví, s --zapsat je opraví
                                        (přes zapis.py, formát souboru zůstane). Popis svazku bere z mezipaměti,
                                        chybějící stáhne – jeden dotaz na svazek, přes brzdu.

Popis svazků se ukládá do pracovni/.cache_aron/<apu_id>.json (ve složce projektu).

Odkaz přes soubor TILE a podpříkaz opravit-odkazy: podle sarsonj/rodokmen-skill, PR #89 (commit efdb929, upstream #18);
oprava se zapisuje funkcí zapis.zapis() místo volání zapis.py.
"""
import glob, http.client, json, math, os, re, shutil, ssl, subprocess, sys, tempfile, time, urllib.error, urllib.request
import concurrent.futures as cf
import xml.etree.ElementTree as ET
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (společný limit dotazů, tools/slusne.py)
import cache  # noqa: E402 – výřez a zmenšení z uloženého skenu
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

API = "https://aron.vychodoceskearchivy.cz/api/aron"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "pracovni", ".cache_aron")


def magick():
    """Cesta k ImageMagicku; když chybí, skončí hned (před stahováním) srozumitelnou hláškou."""
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # ImageMagick 6 bez magick; na Windows je convert.exe jiný program
    if not m:
        sys.exit("Chybí ImageMagick (příkaz magick). Nainstaluj ho (macOS: brew install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick a restart Claude Code) a spusť nástroj znovu.")
    return m


def get(url, binary=False, tries=4):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                data = r.read()
            return data if binary else data.decode("utf-8")
        except (OSError, http.client.HTTPException):   # IncompleteRead je HTTPException, ne OSError
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def volume(apu_id):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, apu_id + ".json")
    if not os.path.exists(path):
        data = get(f"{API}/apu/{apu_id}")
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)
        os.replace(tmp, path)  # atomic, safe when several processes fetch the same volume
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def tiles_by_order(vol):
    out = {}
    for dao in vol.get("digitalObjects", []):
        for f in dao["files"]:
            if f["type"] == "TILE":
                out[f["order"]] = f["referencedFile"]
    return out


def fetch_image(dzi_url, level_offset=1, out="page.jpg", crop=None):
    MAGICK = magick()
    dzi = ET.fromstring(get(dzi_url))
    ns = {"d": "http://schemas.microsoft.com/deepzoom/2009"}
    ts = int(dzi.get("TileSize"))
    ov = int(dzi.get("Overlap"))
    size = dzi.find("d:Size", ns)
    W, H = int(size.get("Width")), int(size.get("Height"))
    maxlevel = math.ceil(math.log2(max(W, H)))
    level = maxlevel - level_offset
    scale = 2 ** level_offset
    w, h = math.ceil(W / scale), math.ceil(H / scale)
    cols, rows = math.ceil(w / ts), math.ceil(h / ts)
    c0, r0, c1, r1 = 0, 0, cols - 1, rows - 1
    if crop:
        x0, y0, x1, y1 = crop
        c0, c1 = int(x0 * w // ts), min(cols - 1, int(x1 * w // ts))
        r0, r1 = int(y0 * h // ts), min(rows - 1, int(y1 * h // ts))
    base = dzi_url[: -len(".dzi")] + "_files"
    tmp = tempfile.mkdtemp(prefix="aron_")
    try:
        jobs = []
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                jobs.append((c, r, f"{base}/{level}/{c}_{r}.jpg", os.path.join(tmp, f"{c}_{r}.jpg")))

        def dl(job):
            c, r, url, p = job
            with open(p, "wb") as f:
                f.write(get(url, binary=True, tries=6))
            return job

        # po jedné: souběžné požadavky přes proxy sandboxu Claude Code končí na IncompleteRead; omezovač je stejně řadí za sebe
        for job in jobs:
            dl(job)
        # a tile with c > 0 (r > 0) carries `ov` extra pixels on its left (top) edge;
        # crop every tile to its own ts x ts cell, then append rows and columns
        # po řádcích: jeden příkaz na celou stránku by na Windows přesáhl limit délky příkazové řádky (32 767 znaků)
        row_files = []
        for r in range(r0, r1 + 1):
            args = [MAGICK]
            for c in range(c0, c1 + 1):
                p = os.path.join(tmp, f"{c}_{r}.jpg")
                cw, ch = min(ts, w - c * ts), min(ts, h - r * ts)
                ox, oy = (ov if c > 0 else 0), (ov if r > 0 else 0)
                args += ["(", p, "-crop", f"{cw}x{ch}+{ox}+{oy}", "+repage", ")"]
            row_files.append(os.path.join(tmp, f"row_{r}.miff"))   # MIFF zachová vlastnosti JPEG (podvzorkování barev)
            subprocess.run(args + ["+append", row_files[-1]], check=True)
        subprocess.run([MAGICK, *row_files, "-append", "-quality", "88", out], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)   # uklidit i při chybě stahování nebo magick
    return out, (W, H)


def sken(vol, n):
    """Celý sken snímku n (soubor PUBLISHED) jedním požadavkem; None, když ve svazku není."""
    for dao in vol.get("digitalObjects", []):
        for f in dao.get("files", []):
            if f.get("type") == "PUBLISHED" and f.get("order") == n:
                return f"{API}/referencedfiles/{f['id']}"
    return None


def fetch_sken(url, level_offset=1, out="page.jpg", crop=None):
    """Stáhne celý sken a z disku udělá výřez a zmenšení. Vrátí (out, (W, H)), nebo None (pak dlaždice)."""
    M = magick()
    data = get(url, binary=True)
    if cache.pripona(data) != ".jpg" or not cache.cely(data):
        return None
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = f"{out}.{os.getpid()}.sken.jpg"
    try:
        with open(tmp, "wb") as f:
            f.write(data)
        r = subprocess.run([M, tmp + "[0]", "-format", "%w %h", "info:"], capture_output=True, text=True)
        W, H = map(int, r.stdout.split())
        if level_offset == 0 and not crop:
            os.replace(tmp, out)   # plné rozlišení: původní sken beze změny (bez dalšího ukládání JPEG)
        elif not cache.odvod(tmp, out, crop, 2 ** level_offset):
            return None
    except ValueError:
        return None
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return out, (W, H)


def bez_snimku(vol, tiles, n):
    """Snímek n ve svazku není: srozumitelná hláška místo KeyError."""
    if not tiles:
        sys.exit(f"Svazek „{vol.get('name', '')}“ nemá v ARONu zveřejněné snímky (scans: 0) – zkus jiný svazek fary "
                 "(bývá i samostatný rejstřík nebo druhopis), nebo ho najdi v prohlížeči ARON.")
    sys.exit(f"Snímek {n} ve svazku není – svazek má snímky {min(tiles)}–{max(tiles)} (aron_img.py <apu_id> info).")


SIT = (urllib.error.URLError, ssl.SSLError, ConnectionError, TimeoutError, http.client.HTTPException)   # chyby sítě (ne místních souborů)


def chyba_archivu(e):
    """Výpadek na straně ARONu (certifikát, jiná stránka místo snímku, server neodpovídá): hláška místo tracebacku."""
    duvod = getattr(e, "reason", e)
    if isinstance(e, http.client.HTTPException):   # IncompleteRead apod.: odpověď se utrhla uprostřed
        sys.exit(f"ARON: odpověď se utrhla ({type(e).__name__}) – server nestíhá, zkus později a po jednom snímku. "
                 "Opakuje-li se to hned při prvním pokusu v sandboxu Claude Code, zkus příkaz mimo sandbox "
                 "(se souhlasem uživatele): proxy sandboxu větší odpovědi občas utrhne.")
    if isinstance(duvod, ssl.SSLError) or isinstance(e, ET.ParseError):
        sys.exit("ARON: obrázkový server má neplatný certifikát nebo místo snímku vrací jinou stránku – chyba na straně "
                 f"archivu ({type(duvod).__name__}). Zkus to později; info a link fungují dál, svazky jde plánovat. "
                 "Kontrolu certifikátu nevypínej.")
    if isinstance(e, urllib.error.HTTPError):
        sys.exit(f"ARON vrátil chybu HTTP {e.code} – chyba na straně archivu, zkus to později.")
    sys.exit(f"ARON neodpovídá ({duvod}) – zkus to později.")


ODKAZ = re.compile(r"https://aron\.vychodoceskearchivy\.cz/apu/([^/\s]+)/dao/([^/\s]+)/file/([^/?#\s]+)")


def odkaz_tile(vol, n):
    """(dao, soubor TILE) snímku n, nebo None. Prohlížeč ARONu najde snímek jen podle souboru typu TILE (dlaždice);
    s id varianty PUBLISHED otevře knihu vždy na prvním snímku."""
    return next(((dao, f) for dao in vol.get("digitalObjects") or [] for f in dao.get("files", [])
                 if f.get("type") == "TILE" and f.get("order") == n), None)


def opravit_odkazy(zapsat):
    """Odkazy v data/zaznamy.json na soubor PUBLISHED → TILE téhož snímku."""
    path = os.path.join(ROOT, "data", "zaznamy.json")
    zaz = json.load(open(path, encoding="utf-8-sig")) if os.path.exists(path) else []
    podle_apu = {}
    for z in zaz:
        m = ODKAZ.fullmatch((z.get("odkaz") or "").strip()) if isinstance(z, dict) else None
        if m:
            podle_apu.setdefault(m.group(1), []).append((z["klic"], m.group(3)))
    oprava, dobre, nevim = [], 0, []
    for apu, zaznamy in podle_apu.items():
        try:
            vol = volume(apu)
        except SIT + (ValueError,) as e:
            nevim += [f"{k} (svazek {apu} se nepodařilo načíst: {e})" for k, _ in zaznamy]
            continue
        soubory = {f.get("id"): f for dao in vol.get("digitalObjects") or [] for f in dao.get("files", [])}
        for klic, fid in zaznamy:
            f = soubory.get(fid)
            if not f:
                nevim.append(f"{klic} (soubor {fid} ve svazku není)")
            elif f.get("type") == "TILE":
                dobre += 1
            elif (t := odkaz_tile(vol, f.get("order"))):
                oprava.append((klic, f["order"], f"https://aron.vychodoceskearchivy.cz/apu/{apu}/dao/{t[0]['id']}/file/{t[1]['id']}"))
            else:
                nevim.append(f"{klic} (snímek {f.get('order')} nemá dlaždice)")
    if zapsat and oprava:
        import zapis   # až tady: při importu ověří, že běží v projektu (data/STAV.md)
    for klic, n, url in oprava:
        print(f"{'opravuji' if zapsat else 'opravit'}: {klic} (snímek {n}) → {url}")
        if zapsat:
            zapis.zapis("zaznamy", klic, {"odkaz": url}, sloucit=True)
    for x in nevim:
        print("nevím:", x)
    print(f"odkazů na ARON: {dobre + len(oprava) + len(nevim)}, v pořádku {dobre}, "
          f"{'opraveno' if zapsat else 'k opravě'} {len(oprava)}, nejasné {len(nevim)}"
          + ("" if zapsat or not oprava else " – opravíš je: aron_img.py opravit-odkazy --zapsat"))


if __name__ == "__main__":
    if sys.argv[1:2] == ["opravit-odkazy"]:
        opravit_odkazy("--zapsat" in sys.argv)
        sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    apu = sys.argv[1]
    if re.fullmatch(r"[0-9a-f]{8}", apu):   # krátký klíč ze svazky.json → celé apu id z pole url
        try:
            u = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "svazky.json"), encoding="utf-8")).get(apu, {}).get("url", "")
        except (OSError, ValueError):
            u = ""
        m = re.search(r"/apu/([0-9a-f]{8}-[0-9a-f-]{27})", u)
        if m:
            apu = m[1]
        else:
            sys.exit(f"{apu} je jen krátký klíč a ve data/svazky.json k němu není odkaz: použij celé apu id (aron_search.py).")
    try:
        vol = volume(apu)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            sys.exit(f"Svazek {apu} v ARONu není (HTTP 404) – zkontroluj apu_id (celé id z aron_search.py, krátký 8znakový klíč se doplní ze svazky.json); "
                     "některé svazky z hledání ARON samotný nezveřejňuje, zkus jiný svazek fary.")
        chyba_archivu(e)
    except SIT + (ValueError,) as e:
        chyba_archivu(e)
    tiles = tiles_by_order(vol)
    if sys.argv[2] == "info":
        print(vol["name"], "|", vol.get("description"))
        print("scans:", len(tiles))
        sys.exit(0)
    if sys.argv[2] == "svazek":
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(root, "data", "svazky.json")
        sv = json.load(open(path, encoding="utf-8-sig")) if os.path.exists(path) else {}
        fond, _, rest = vol["name"].partition(": ")
        sv[apu[:8]] = dict(archiv=fond if rest else "", portal="ARON", svazek=rest or vol["name"],
                           popis=(vol.get("description") or "")[:300], snimku=len(tiles),
                           url=f"https://aron.vychodoceskearchivy.cz/apu/{vol['id']}")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(sv, f, ensure_ascii=False, indent=1)
        print(apu[:8], "->", sv[apu[:8]]["svazek"])
        sys.exit(0)
    if sys.argv[2] == "rozsah":
        if len(sys.argv) < 4 or not re.fullmatch(r"\d+-\d+", sys.argv[3]):
            sys.exit("rozsah: zadej <od-do>, např. aron_img.py <apu_id> rozsah 546-578")
        od, do = map(int, sys.argv[3].split("-"))
        lo = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        slozka = sys.argv[5] if len(sys.argv) > 5 else os.path.join("pracovni", "aron_" + apu[:8])
        os.makedirs(slozka, exist_ok=True)
        chybi, za_sebou = [], 0
        for n in range(od, do + 1):
            cil = os.path.join(slozka, f"s{n}.jpg")
            if os.path.exists(cil):
                print(f"s{n}: už je, přeskakuji")
                continue
            if n not in tiles:
                print(f"s{n}: SELHALO – svazek má snímky {min(tiles, default=0)}–{max(tiles, default=0)}")
                chybi.append(n)
                continue
            cas, cast = time.time(), os.path.join(slozka, f"s{n}.part.jpg")
            try:
                v = None
                if sken(vol, n):
                    try:
                        v = fetch_sken(sken(vol, n), lo, cast, None)
                    except SIT:
                        v = None
                if not v:
                    v = fetch_image(tiles[n], lo, cast, None)
                os.replace(cast, cil)
                za_sebou = 0
                print(f"s{n}: OK {time.time() - cas:.0f} s")
            except (SystemExit, Exception) as e:   # chyba jednoho snímku nesmí zahodit zbytek dávky
                if os.path.exists(cast):
                    os.remove(cast)
                za_sebou += 1
                chybi.append(n)
                print(f"s{n}: SELHALO {type(e).__name__}: {e}")
                if za_sebou >= 3:
                    print("Tři selhání za sebou – server nestíhá nebo blokuje. Skončil jsem; zkus později "
                          "(nejdřív jeden snímek).")
                    chybi += list(range(n + 1, do + 1))
                    break
        print(f"hotovo {do - od + 1 - len(chybi)} z {do - od + 1}" + (f"; chybí: {chybi}" if chybi else ""))
        sys.exit(1 if chybi else 0)
    if sys.argv[2] == "link":
        n = int(sys.argv[3])
        t = odkaz_tile(vol, n)
        if not t:
            bez_snimku(vol, tiles, n)
        print(f"https://aron.vychodoceskearchivy.cz/apu/{apu}/dao/{t[0]['id']}/file/{t[1]['id']}")
        sys.exit(0)
    n = int(sys.argv[2])
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    out = sys.argv[4] if len(sys.argv) > 4 else f"{apu[:8]}_{n:04d}.jpg"
    crop = tuple(float(v) for v in sys.argv[5].split(",")) if len(sys.argv) > 5 else None
    if n not in tiles:
        bez_snimku(vol, tiles, n)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    vysledek = None
    if sken(vol, n):
        try:
            vysledek = fetch_sken(sken(vol, n), lo, out, crop)
        except SIT:
            vysledek = None
        if not vysledek:
            print("Celý sken nejde stáhnout – zkouším dlaždice (pomalejší).", file=sys.stderr)
    try:
        path, dims = vysledek or fetch_image(tiles[n], lo, out, crop)
    except SIT + (ET.ParseError,) as e:
        chyba_archivu(e)
    print(path, "full size", dims)
