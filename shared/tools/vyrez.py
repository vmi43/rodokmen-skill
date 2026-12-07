#!/usr/bin/env python3
"""Výřez zápisu ze staženého snímku stránky (z jakéhokoli portálu).

Použití:
  vyrez.py <snimek.jpg> <klic> [x0,y0,x1,y1] [--kontrast | --vylepsit]
      x0..y1 = oblast zápisu jako zlomky šířky a výšky stránky (0..1); bez nich se bere celá stránka.
      Uloží zdroje/<klic>.jpg (plné rozlišení) a vyrezy/<klic>.jpg (zmenšeno na max. 1800 px pro web).
      Oblast si zapamatuje v pracovni/vyrezy_oblasti.json – `ramecek.py <klic> --stranka …` pak bere souřadnice
      čteného místa na celé stránce (stejně jako tady a v overit.py) a sám je přepočítá na výřez.
      --kontrast = vybledlý zápis: šedá škála, papír vybělit a písmo ztmavit (obojí ve zdroje/ i vyrezy/).
      --vylepsit = vybledlý nebo tmavý snímek, nerovnoměrně osvětlený: šedá, místní vyrovnání kontrastu (CLAHE),
                   posun úrovní a doostření. Jen když originál nejde přečíst – na zkoušku nejdřív overit.py s týmž
                   přepínačem; oba přepínače spolu nejdou.

Výřez dělejte velkoryse: celý zápis včetně hlavičky sloupců, okrajových poznámek a podpisů.
Potřebuje ImageMagick (příkaz `magick`).

Původ: --vylepsit (vylepseni()) a pamatování oblasti (zapamatuj_oblast()) převzato z sarsonj/rodokmen-skill
PR #89 (upstream #37), commit efdb929.
"""
import glob, json, os, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Vybledlé snímky: nejsvětlejších 35 % pixelů (papír) do bílé, nejtmavší 2 % do černé. Řídí se rozložením jasu,
# takže funguje i vedle tmavých předtištěných linek (pevné -level by tam písmo skoro nezměnilo).
KONTRAST = ["-colorspace", "Gray", "-contrast-stretch", "2%x35%"]
CLAHE = "25x25%+128+4"


def vylepseni(m):
    """Úprava vybledlého nebo tmavého snímku (--vylepsit). -clahe (místní vyrovnání kontrastu) umí jen ImageMagick
    7.0.8-24 a novější – bez něj zbytek úprav."""
    clahe = subprocess.run([m, "-size", "8x8", "xc:gray", "-clahe", CLAHE, "null:"], capture_output=True).returncode == 0
    return (["-colorspace", "Gray"] + (["-clahe", CLAHE] if clahe else [])
            + ["-contrast-stretch", "1%x50%", "-level", "5%,70%", "-unsharp", "0x1.2+1.2+0.02"])


def uprava_z_argumentu(argv, m):
    """(úprava obrazu podle --kontrast / --vylepsit, argumenty bez nich); oba naráz odmítne."""
    kontrast, vylepsit = "--kontrast" in argv, "--vylepsit" in argv
    if kontrast and vylepsit:
        sys.exit("--kontrast a --vylepsit nejdou spolu – vyber jeden (zkus oba v overit.py a porovnej).")
    args = [a for a in argv if a not in ("--kontrast", "--vylepsit")]
    return (KONTRAST if kontrast else vylepseni(m) if vylepsit else []), args


def magick():
    """Cesta k ImageMagicku; když chybí, skončí hned (před stahováním) srozumitelnou hláškou."""
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # ImageMagick 6 bez magick; na Windows je convert.exe jiný program
    if not m:
        sys.exit("Chybí ImageMagick (příkaz magick). Nainstaluj ho (macOS: brew install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick a restart Claude Code) a spusť nástroj znovu.")
    return m


def main():
    if len([a for a in sys.argv[1:] if a not in ("--kontrast", "--vylepsit")]) < 2:
        sys.exit(__doc__)
    MAGICK = magick()
    uprava, args = uprava_z_argumentu(sys.argv[1:], MAGICK)
    src, key = args[0], args[1]
    full = os.path.join(ROOT, "zdroje", key + ".jpg")
    small = os.path.join(ROOT, "vyrezy", key + ".jpg")
    if os.path.abspath(src) in (os.path.abspath(full), os.path.abspath(small)):   # jinak by se vstup přepsal výřezem
        sys.exit(f"Vstup {src} je zároveň výstup výřezu – nástroj by ho přepsal a další oprava by ořezávala už "
                 "oříznutý obrázek. Výřez dělej ze snímku celé stránky (pracovni/…, nebo cache.py najdi <adresa>); "
                 "když máš jen tento soubor, zkopíruj ho nejdřív do pracovni/ a výřez udělej z kopie.")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    os.makedirs(os.path.dirname(small), exist_ok=True)
    oblast = [0, 0, 1, 1]
    cmd = [MAGICK, src, "-auto-orient"]   # fotky z mobilu: otočit podle EXIF (EXIF i s GPS pak smaže +profile, barevný profil ICC zůstane)
    if len(args) > 2:
        x0, y0, x1, y1 = (float(v) for v in args[2].split(","))
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):   # pixely by ImageMagick jen varoval a uložil celou stránku
            sys.exit(f"Oblast {args[2]} musí být zlomky 0..1 (x0 < x1, y0 < y1), ne pixely – "
                     "např. 0.1,0.25,0.9,0.6 = od 10 % do 90 % šířky a od 25 % do 60 % výšky.")
        w, h = (int(v) for v in subprocess.run([MAGICK, src + "[0]", "-auto-orient", "-format", "%w %h", "info:"],
                                                capture_output=True, text=True, check=True).stdout.split())
        cmd += ["-crop", f"{round((x1 - x0) * w)}x{round((y1 - y0) * h)}+{round(x0 * w)}+{round(y0 * h)}", "+repage"]
        oblast = [x0, y0, x1, y1]
    cmd += uprava
    subprocess.run(cmd + ["+profile", "!icc,*", "+set", "comment", "-quality", "90", full], check=True)
    subprocess.run([MAGICK, full, "-resize", "1800x1800>", "-quality", "85", small], check=True)
    zapamatuj_oblast(key, oblast)
    print("uloženo:", full, "a", small, "(upravený kontrast – poznamenej to v přepisu)" if uprava else "")
    try:   # podmínky portálu: výřez smí do veřejného webu jen když to portál dovoluje (reference/podminky.md)
        import podminky
        h = podminky.hlaska_obrazku(ROOT, key)
    except ImportError:
        h = None
    if h:
        print(f"POZOR: {h}")


def zapamatuj_oblast(key, oblast):
    """Oblast výřezu na stránce pro `ramecek.py --stranka` (pracovni/, na web nejde). Zápis přes dočasný soubor;
    dva výřezy uložené v téže chvíli si záznam přepsat mohou – pak ramecek.py o oblast požádá (--vyrez)."""
    path = os.path.join(ROOT, "pracovni", "vyrezy_oblasti.json")
    try:
        d = json.load(open(path, encoding="utf-8"))
        d = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        d = {}
    d[key] = oblast
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


if __name__ == "__main__":
    main()
