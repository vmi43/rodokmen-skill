#!/usr/bin/env python3
"""Zařazení ručně stažených knih (složka s `obsah.txt` v knihy/ nebo pracovni/) do projektu – bez sítě, nic nestahuje.

Použití (z kořene projektu):
  zarad.py [knihy/<složka> …]                    náhled: co by se udělalo a co nesedí (nic nemění)
  zarad.py [knihy/<složka> …] --proved           provede: přesune a přejmenuje složku a snímky, napíše obsah.md, zapíše svazky.json
  zarad.py … --ignoruj-pocet                     zařadí i složku, kde se počet snímků liší od údaje v obsah.txt
Bez složek vezme všechny složky v knihy/ a pracovni/ s obsah.txt, které ještě nejsou zařazené (nekončí na `_manual`).

Co udělá (postup v reference/portaly.md, „Ručně stažené knihy“):
  - klíč svazku z odkazu v obsah.txt: eBadatelna `ebad_<matrikaId>`, archiválie `ebad_a_<id>` (je-li ve svazky.json už
    `archivalie_<id>`, zůstane tak), ARON prvních 8 znaků apu (složka `aron_<apu8>_…`);
  - složka → `knihy/<klíč>_<název>_manual/` (i ze staré cesty pracovni/; knihy/ je mimo git a úklid pracovni/ se jí
    nedotkne), snímky → `s<n>.jpg` podle pořadí (čísla z názvů souborů jen třídí);
  - `obsah.md` (koncept z obsah.txt i s rozvržením knihy z „Obecného popisu“; doplň, co chybí), záznam ve svazky.json s `"upload": "manual"` (přes zapis.py);
    u nové matriky z eBadatelny název složí z polí stránky: „Žleby 16, N 1839–1872, původní název D“;
  - stejnou knihu staženou podruhé pozná: porovná snímky s tou v knihy/ a řekne, jestli jsou bajtově shodné;
  - hlásí rozpory: název × původce (překlep v prvním řádku obsah.txt), počet snímků × údaj v obsah.txt, název × záznam ve svazky.json, jiný klíč v názvu složky;
  - vypíše strojové kopie téhož svazku (nemaže je; je-li kopie jen snímky a `stahovani.log` a počty sedí, vypíše hotový
    příkaz `rm -r`, který pustí uživatel) a místa v textech projektu, kde zůstaly staré cesty (přepiš přes /replace).
  - je-li v projektu `data/ke_stazeni.md` (seznam knih, které stahuje uživatel), odškrtne po zařazení řádek té knihy
    (najde ho podle čísla knihy v odkazu na matriku nebo ZIP, jinak podle názvu knihy a odkaz doplní; `[ ]` → `[x]`);
  - po zařazení obnoví přehled stažených knih data/stazene_svazky.md (tools/prehled_svazku.py).
Nic nemaže. Strojové kopie smaž ručně až po shodě počtů a po diffu toho, co zmizelo.
"""
import glob, hashlib, json, os, re, shlex, subprocess, sys, unicodedata
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRAC = os.path.join(ROOT, "pracovni")
KNIHY = os.path.join(ROOT, "knihy")   # celé knihy; stejný název drží novy_projekt.py (migrace) a kontrola.py
SCANS = re.compile(r"(?im)^(?:number of scans|scans|počet snímků|snímky)[ \t]*[:\n][ \t]*(\d+)")
OBRAZEK = re.compile(r"\.jpe?g$", re.I)


def slug(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_") or "svazek"


def pole(txt, *popisky):
    """Hodnota pod řádkem s popiskem (eBadatelna: popisek a hodnota na dalším řádku; ARON: VELKÝMI)."""
    radky = [r.strip() for r in txt.splitlines()]
    for i, r in enumerate(radky):
        if r.lower() in [p.lower() for p in popisky] and i + 1 < len(radky) and radky[i + 1] not in ("", "---"):
            return radky[i + 1]
    return ""


def rozpoznej(txt, slozka):
    """(portál, klíč ve svazky.json, předpona složky, id, url, typ) podle odkazu v obsah.txt."""
    m = re.search(r"matrikaId/(\d+)", txt)
    if m:
        return "eBadatelna", f"ebad_{m[1]}", f"ebad_{m[1]}", m[1], f"https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/{m[1]}", ""
    m = re.search(r"archivalieId/(\d+)", txt)
    if m:
        return "eBadatelna", f"ebad_a_{m[1]}", None, m[1], f"https://ebadatelna.soapraha.cz/pages/ArchivaliePage/archivalieId/{m[1]}", "archivalie"
    m = re.search(r"aron\.vychodoceskearchivy\.cz/apu/([0-9a-f]{8})(?:-[0-9a-f-]{27})?", txt) \
        or re.search(r"_00190_([0-9a-f]{8})_", slozka)
    if m:
        plny = re.search(r"/apu/([0-9a-f]{8}-[0-9a-f-]{27})", txt)
        return ("ARON", m[1], f"aron_{m[1]}", m[1], f"https://aron.vychodoceskearchivy.cz/apu/{plny[1]}" if plny else "", "")
    return None


def obrazky(slozka):
    """Snímky seřazené podle čísla v názvu (jinak podle jména); (seznam, upozornění)."""
    soubory = [f for f in os.listdir(slozka) if OBRAZEK.search(f) and not f.endswith(".part.jpg")]

    def klic(f):
        c = re.findall(r"\d+", os.path.splitext(f)[0])
        return (int(c[-1]) if c else 0, f)
    soubory.sort(key=klic)
    cisla = [klic(f)[0] for f in soubory]
    upoz = "" if cisla == list(range(1, len(soubory) + 1)) else "čísla v názvech nenavazují od 1, očísluji podle pořadí"
    return soubory, upoz


def roky(txt):
    r = pole(txt, "Date from to", "DATACE VZNIKU")
    return r.replace(" - ", "–") if r else ""


def druhy(txt):
    """„N, O, Z 1784–1799, rejstřík 1784–1799“ z polí „Narození / index“ … (první řádek zápisy, druhý rejstřík)."""
    radky = [r.strip() for r in txt.splitlines()]
    out = []
    for posun, uvod in ((1, ""), (2, "rejstřík ")):
        podle_let = {}
        for zkratka, popisky in (("N", ("narození / index", "births / index")), ("O", ("oddaní / index", "marriages / index")),
                                 ("Z", ("zemřelí / index", "deaths / index"))):
            i = next((i for i, r in enumerate(radky) if r.lower() in popisky), None)
            leta = radky[i + posun] if i is not None and i + posun < len(radky) else ""
            if re.match(r"\d{4}", leta):
                podle_let.setdefault(leta.replace(" - ", "–"), []).append(zkratka)
        casti = [f"{', '.join(z)} {leta}" for leta, z in podle_let.items()]
        if casti:
            out.append(uvod + ", ".join(casti))
    return ", ".join(out)


def nazev_matriky(txt, prvni):
    """(název svazku, poznámka) matriky z eBadatelny. První řádek obsah.txt bývá bez diakritiky a s překlepem,
    jméno farnosti je správně v poli „Původce“; číslo knihy je jen v prvním řádku."""
    misto = re.sub(r"\s*\(.*$", "", pole(txt, "Původce", "Provenance")).strip()
    jmeno, poznamka = prvni, ""
    if misto:
        sm, sp = slug(misto), slug(prvni)
        if sp == sm or sp.startswith(sm + "_"):
            jmeno = " ".join([misto] + re.split(r"[\s_-]+", prvni.strip())[len(sm.split("_")):])
        else:
            poznamka = (f"název „{prvni}“ neodpovídá původci „{misto}“ (překlep?): je-li to tak, oprav první řádek obsah.txt "
                        "před --proved, jinak překlep zůstane v názvu složky")
    puvodni = pole(txt, "Původní název", "Original name")
    return ", ".join(x for x in (jmeno, druhy(txt) or roky(txt), f"původní název {puvodni}" if puvodni else "") if x), poznamka


def rozvrzeni(txt):
    """Text „Obecného popisu matriky“ z eBadatelny (roky a vsi → snímky a strany), prázdný, když tam není."""
    m = re.search(r"(?sm)^(?:Obecný popis matriky|General description of the register)[ \t]*\n(.*?)"
                  r"(?=^(?:Informace o nematričních zápisech|Information about non register records|Detail původce|Lokality|Localities)\b|\Z)", txt)
    t = m[1].strip() if m else ""
    return "" if t.strip("- \n") == "" else t


def otisk(cesta):
    with open(cesta, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def uz_stazena(zdroj, obr, predpona):
    """Věta o knize, která už v knihy/ je (None, když není): shodná kopie, nebo v čem se liší."""
    for d in sorted(glob.glob(os.path.join(KNIHY, predpona + "_*_manual")) + glob.glob(os.path.join(KNIHY, predpona + "_manual"))):
        if os.path.abspath(d) == os.path.abspath(zdroj):
            continue
        kde, mam = os.path.relpath(d, ROOT), obrazky(d)[0]
        if len(mam) != len(obr):
            return f"kniha už je stažená v {kde}, ale má {len(mam)} snímků a nová složka {len(obr)}: porovnej je, než jednu z nich smažeš"
        jine = [n for n, (a, b) in enumerate(zip(obr, mam), 1)
                if os.path.getsize(os.path.join(zdroj, a)) != os.path.getsize(os.path.join(d, b))
                or otisk(os.path.join(zdroj, a)) != otisk(os.path.join(d, b))]
        if jine:
            return (f"kniha už je stažená v {kde}; liší se {len(jine)} z {len(obr)} snímků (např. č. {', '.join(map(str, jine[:5]))}): "
                    "porovnej rozlišení a nech lepší verzi")
        navic = sorted(set(os.listdir(zdroj)) - set(obr) - {"obsah.txt", ".DS_Store"})
        return (f"duplikát: kniha už je v {kde} a všech {len(obr)} snímků je bajtově shodných; "
                + (f"nová složka má navíc {', '.join(navic[:5])}, prohlédni je před smazáním" if navic else
                   f"novou složku může uživatel smazat: rm -r {shlex.quote(os.path.relpath(zdroj, ROOT))}"))
    return None


def nazev_aron(txt):
    m = re.search(r"(?m)^Státní oblastní archiv[^:\n]*:\s*(.+)$", txt)
    return re.sub(r"^Sbírka matrik Východočeského kraje,\s*", "", m[1].strip()) if m else ""


def plan(slozka, svazky):
    jmeno = os.path.basename(slozka.rstrip("/\\"))
    txt = open(os.path.join(slozka, "obsah.txt"), encoding="utf-8", errors="replace").read()
    p = {"zdroj": slozka, "jmeno": jmeno, "problemy": [], "poznamky": [], "txt": txt}
    r = rozpoznej(txt, jmeno)
    if not r:
        p["problemy"].append("v obsah.txt není odkaz s matrikaId, archivalieId ani apu (ARON): zařaď ručně")
        return p
    portal, klic, predpona, ident, url, typ = r
    if typ == "archivalie" and f"archivalie_{ident}" in svazky:
        klic = f"archivalie_{ident}"
    p.update(portal=portal, klic=klic, ident=ident, typ=typ)
    predpona = predpona or klic
    prvni = next((x.strip() for x in txt.splitlines() if x.strip()), "")
    stary = svazky.get(klic, {})
    if url == "" and stary.get("url"):
        url = stary["url"]
    # ARON: svazky.json mívá název bez obce („Sbírka matrik …, sign.: 148“), obsah.txt „Lhota 148“ – složku pojmenuj z obsah.txt
    jmeno_svazku = (prvni if portal == "ARON" and prvni else (stary.get("svazek") or prvni)).split(",")[0]
    p["slozka_nova"] = os.path.join(KNIHY, f"{predpona}_{slug(jmeno_svazku)}_manual")
    obr, upoz = obrazky(slozka)
    p["obrazky"] = obr
    if upoz:
        p["poznamky"].append(upoz)
    ocekavano = SCANS.search(txt)
    ocekavano = int(ocekavano[1]) if ocekavano else stary.get("snimku")
    if ocekavano is None:
        p["poznamky"].append(f"počet snímků neověřen (obsah.txt ho nemá, svazky.json také); ve složce {len(obr)}")
    elif ocekavano != len(obr):
        p["problemy"].append(f"počet snímků: ve složce {len(obr)}, podle {'obsah.txt' if SCANS.search(txt) else 'svazky.json'} {ocekavano}")
    if not obr:
        p["problemy"].append("ve složce nejsou žádné snímky (.jpg)")
    sa, sb = slug(prvni), slug(stary.get("svazek", ""))
    sign = re.search(r"sign\.?:\s*([\w/.-]+)", stary.get("svazek", ""))
    aron_shoda = portal == "ARON" and sign and sign[1] in txt   # klíč (apu) sedí a signatura je v obsah.txt = týž svazek
    if stary.get("svazek") and prvni and not aron_shoda and not (sb.startswith(sa) or sa.startswith(sb)):   # „loucen-05“ × „Loučeň 05, N 1800–…“ je shoda
        p["problemy"].append(f"název z obsah.txt „{prvni}“ se liší od svazky.json „{stary['svazek']}“: ověř, že složka patří ke svazku")
    m = re.search(r"(?:ebad_a?_?|archivalie_|aron_)(\d+|[0-9a-f]{8})", jmeno)
    if m and m[1] != ident:
        p["problemy"].append(f"název složky obsahuje jiný klíč ({m[1]}) než odkaz v obsah.txt ({ident})")
    duplikat = uz_stazena(slozka, obr, predpona)
    if duplikat:
        p["problemy"].append(duplikat)
    elif os.path.exists(p["slozka_nova"]):
        p["problemy"].append(f"cílová složka už existuje: {p['slozka_nova']}")
    zaznam = dict(stary)
    zaznam.update(portal=portal, snimku=len(obr), upload="manual")
    if url:
        zaznam["url"] = url
    if typ:
        zaznam["typ"] = typ
    if not stary:
        if portal == "ARON":
            zaznam["archiv"] = "SOA Hradec Králové – Sbírka matrik Východočeského kraje"
            zaznam["svazek"] = ", ".join(x for x in (prvni, nazev_aron(txt)) if x)
            zaznam["popis"] = pole(txt, "MATRIČNÍ MÍSTO")[:300]
        elif typ:
            misto, fond = pole(txt, "Místo uložení", "Storage place"), pole(txt, "Archivní fond", "Archival fund")
            zaznam["archiv"] = " – ".join(x for x in (misto or "SOA Praha", fond or "archiválie") if x)
            popis = pole(txt, "Popis archiválie", "Description")
            if popis:
                zaznam["popis"] = popis[:300]
            zaznam["svazek"] = ", ".join(x for x in (pole(txt, "Original title") or prvni, roky(txt),
                                                      "inv. č. " + pole(txt, "Inventory number") if pole(txt, "Inventory number") else "",
                                                      "sign. " + pole(txt, "Signature") if pole(txt, "Signature") else "") if x)
        else:
            zaznam["archiv"] = "SOA Praha – Sbírka matrik"
            zaznam["svazek"], poznamka = nazev_matriky(txt, prvni)
            if poznamka:
                p["poznamky"].append(poznamka)
        if portal == "eBadatelna":
            lok = re.search(r"(?s)\n(?:Localities|Lokality)\n(.*?)\n(?:\n|https://)", txt)
            if lok:
                zaznam["popis"] = ", ".join(l.split(" / ")[0].strip() for l in lok[1].splitlines() if l.strip())[:300]
    p["zaznam"] = zaznam
    p["predpona"] = predpona
    return p


def kopie_a_odkazy(p):
    """Strojové kopie téhož svazku a staré cesty v textech projektu."""
    out = []
    klice = {p["klic"], p["predpona"], f"ebad_{p['ident']}", f"archivalie_{p['ident']}", f"ebad_a_{p['ident']}", f"aron_{p['ident']}"}
    for d in sorted(glob.glob(os.path.join(PRAC, "*/"))):
        n = os.path.basename(d.rstrip("/\\"))
        if d.rstrip("/\\") in (p["zdroj"].rstrip("/\\"), p["slozka_nova"].rstrip("/\\")) or n.endswith("_manual"):
            continue
        if any(n == k or n.startswith(k + "_") for k in klice):
            nk = len(glob.glob(os.path.join(d, 's*.jpg')))
            out.append(f"strojová kopie: pracovni/{n} ({nk} snímků) – nemažu")
            jine = sorted(f for f in os.listdir(d) if not re.fullmatch(r"s\d+\.jpg|stahovani\.log", f))
            if jine:
                out.append(f"  v kopii jsou i jiné soubory ({', '.join(jine[:5])}{' …' if len(jine) > 5 else ''}): nemazat bez prohlídky")
            elif nk != len(p["obrazky"]):
                out.append(f"  počet snímků kopie ({nk}) a nové knihy ({len(p['obrazky'])}) nesedí: nemazat, dokud se to nevysvětlí")
            else:
                out.append(f"  smazání po kontrole (spustí uživatel, ne Claude): rm -r 'pracovni/{n}'")
    stare = {p["jmeno"]} | {re.sub(r"^.*pracovni/", "", x.split(": ")[1].split(" (")[0]) for x in out if x.startswith("strojová kopie")}
    hity = []
    for f in glob.glob(os.path.join(ROOT, "*.md")) + glob.glob(os.path.join(ROOT, "data", "*.md")) \
            + glob.glob(os.path.join(ROOT, "data", "*.json")) + glob.glob(os.path.join(ROOT, "docs", "*.md")):
        try:
            for i, r in enumerate(open(f, encoding="utf-8"), 1):
                if any(s and s in r for s in stare):
                    hity.append(f"{os.path.relpath(f, ROOT)}:{i}")
        except (OSError, UnicodeDecodeError):
            pass
    if hity:
        out.append("staré cesty v textech (přepiš přes /replace): " + ", ".join(hity[:15]) + (" …" if len(hity) > 15 else ""))
    return out


def obsah_md(p):
    z = p["zaznam"]
    popis = rozvrzeni(p["txt"])
    return (f"# {z.get('svazek', p['jmeno'])}\n\nKlíč: `{p['klic']}`; {z.get('archiv', '')} ({z['portal']}); "
            f"{z['snimku']} snímků; stažení ručně.\n\nOdkaz: {z.get('url', '–')}\n\n"
            "Co kniha obsahuje (rejstříky a na kterých snímcích, rozsah let, farnost): **doplnit z `obsah.txt`**.\n"
            + (f"\n## Rozvržení knihy (opsáno z „Obecného popisu“ archivu; „s.“ = snímek, „pag.“/„fol.“ = strana nebo list)\n\n"
               f"```\n{popis}\n```\n" if popis else ""))


def bunky(radek):
    return re.split(r"(?<!\\)\|", radek)


def radek_podle_nazvu(radky, p):
    """Index neodškrtnutého řádku bez odkazu na jinou knihu, který knihu uvádí jménem (sloupec Kniha, nebo „Matrika: id doplnit (Lhota 28)“),
    a pořadí sloupce Matrika. Při víc shodách nic (None) – nehádat."""
    def bez_nul(s):
        return re.sub(r"(?<!\d)0+(?=\d)", "", slug(s))
    jmena = {bez_nul(x.split(",")[0]) for x in (p["zaznam"].get("svazek", ""), next((r.strip() for r in p["txt"].splitlines() if r.strip()), ""))}
    jmena = {j for j in jmena if re.search(r"\d", j)}
    hlava, hity = None, []
    for i, r in enumerate(radky):
        if not r.lstrip().startswith("|"):
            continue
        b = [x.strip() for x in bunky(r)]
        if "Kniha" in b and "Matrika" in b:
            hlava = (b.index("Kniha"), b.index("Matrika"))
            continue
        if not hlava or "[ ]" not in r or len(b) <= max(hlava) or re.search(r"matrikaId/\d|archivalieId/\d|/apu/[0-9a-f]", r):
            continue
        kniha, matrika = bez_nul(b[hlava[0]]), bez_nul(b[hlava[1]])
        if any(re.match(re.escape(j) + r"(?![0-9a-z])", kniha) or re.search(r"(?<![0-9a-z])" + re.escape(j) + r"(?![0-9a-z])", matrika) for j in jmena):
            hity.append((i, hlava[1]))
    return hity[0] if len(hity) == 1 else None


def odskrtni(p):
    """Odškrtne v data/ke_stazeni.md řádek zařazené knihy; vrátí větu do výpisu (None, když soubor v projektu není)."""
    cesta = os.path.join(ROOT, "data", "ke_stazeni.md")
    if not os.path.exists(cesta):
        return None
    if p["portal"] == "ARON":
        vzor = re.compile(rf"/apu/{re.escape(p['ident'])}")
    else:
        vzor = re.compile(rf"{'archivalieId' if p['typ'] == 'archivalie' else 'matrikaId'}/{re.escape(p['ident'])}(?!\d)")
    with open(cesta, encoding="utf-8", newline="") as f:
        radky = f.read().split("\n")
    n = 0
    for i, r in enumerate(radky):
        if r.lstrip().startswith("|") and "[ ]" in r and vzor.search(r):
            radky[i] = r.replace("[ ]", f"[x] zařazeno `{p['klic']}`", 1)
            n += 1
    if not n:
        hit = radek_podle_nazvu(radky, p)
        if hit:
            i, sl = hit
            b = bunky(radky[i])
            url = p["zaznam"].get("url", "")
            if url:
                b[sl] = f" {(b[sl].strip() + ' ' + url).lstrip('– ')} "
            radky[i] = "|".join(b).replace("[ ]", f"[x] zařazeno `{p['klic']}`", 1)
            n = 1
    if not n:
        return "data/ke_stazeni.md: není tam neodškrtnutý řádek s odkazem ani s názvem této knihy, nic neodškrtnuto"
    with open(cesta, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(radky))
    return f"data/ke_stazeni.md: odškrtnuto {n} ř."


def proved(p):
    z = p["slozka_nova"]
    for n, f in enumerate(p["obrazky"], 1):   # dvoufázově, aby se nové názvy nepotkaly se starými
        os.rename(os.path.join(p["zdroj"], f), os.path.join(p["zdroj"], f"__{n}.tmp"))
    for n in range(1, len(p["obrazky"]) + 1):
        os.rename(os.path.join(p["zdroj"], f"__{n}.tmp"), os.path.join(p["zdroj"], f"s{n}.jpg"))
    os.makedirs(KNIHY, exist_ok=True)
    os.rename(p["zdroj"], z)
    md = os.path.join(z, "obsah.md")
    if not os.path.exists(md):
        with open(md, "w", encoding="utf-8", newline="\n") as f:
            f.write(obsah_md(p))
    vstup = os.path.join(PRAC, f"_zarad_{p['klic']}.json")
    with open(vstup, "w", encoding="utf-8", newline="\n") as f:
        json.dump(p["zaznam"], f, ensure_ascii=False)
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "zapis.py"), "svazky", p["klic"], vstup, "--sloucit"],
                           capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    finally:
        os.remove(vstup)
    if r.returncode:
        sys.exit(f"zapis.py selhal (složka už je přejmenovaná na {z}):\n{r.stdout}{r.stderr}")
    # zpětné čtení: co jsme zapsali, musí být na disku
    sv = json.load(open(os.path.join(ROOT, "data", "svazky.json"), encoding="utf-8"))
    ok = sv.get(p["klic"], {}).get("upload") == "manual" and all(os.path.exists(os.path.join(z, f"s{n}.jpg"))
                                                               for n in range(1, len(p["obrazky"]) + 1))
    print("  hotovo, ověřeno zpětným čtením" if ok else "  POZOR: zpětné čtení nesedí, zkontroluj složku a svazky.json")
    if ok:
        veta = odskrtni(p)
        if veta:
            print("  " + veta)
    return ok


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        sys.exit(__doc__)
    if not os.path.exists(os.path.join(ROOT, "data", "STAV.md")):
        sys.exit(f"{ROOT} není složka projektu (chybí data/STAV.md). Spusť projektovou kopii z kořene projektu.")
    svp = os.path.join(ROOT, "data", "svazky.json")
    svazky = json.load(open(svp, encoding="utf-8")) if os.path.exists(svp) else {}
    slozky = [os.path.abspath(a) for a in arg] or [d.rstrip("/\\") for kde in (KNIHY, PRAC)
                                                    for d in sorted(glob.glob(os.path.join(kde, "*/")))
                                                    if os.path.exists(os.path.join(d, "obsah.txt"))
                                                    and not d.rstrip("/\\").endswith("_manual")]
    if not slozky:
        sys.exit("Není co zařadit (žádná složka s obsah.txt mimo `_manual`).")
    ok_vse, zarazeno = True, 0
    for s in slozky:
        if not os.path.exists(os.path.join(s, "obsah.txt")):
            print(f"{s}: chybí obsah.txt, zeptej se uživatele na údaje (portaly.md, „Co má obsah.txt říct“)")
            ok_vse = False
            continue
        p = plan(s, svazky)
        print(f"\n{os.path.basename(s)}")
        if "klic" in p:
            print(f"  klíč {p['klic']} ({p['portal']}) → {os.path.relpath(p['slozka_nova'], ROOT)}, {len(p['obrazky'])} snímků → s1…s{len(p['obrazky'])}.jpg")
            print(f"  svazky.json: {p['zaznam'].get('svazek', '')} | {p['zaznam'].get('archiv', '')}")
            for x in kopie_a_odkazy(p):
                print("  " + x)
        for x in p["poznamky"]:
            print("  poznámka: " + x)
        for x in p["problemy"]:
            print("  PROBLÉM: " + x)
        if p["problemy"] and not ("--ignoruj-pocet" in sys.argv and all(x.startswith("počet snímků") for x in p["problemy"])):
            ok_vse = False
            if "--proved" in sys.argv:
                print("  přeskočeno")
            continue
        if "--proved" in sys.argv:
            ok_vse = proved(p) and ok_vse
            zarazeno += 1
    prehled = os.path.join(ROOT, "tools", "prehled_svazku.py")
    if zarazeno and os.path.exists(prehled):
        r = subprocess.run([sys.executable, "-I", prehled], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        print("\n" + (r.stdout + r.stderr).strip())
        ok_vse = ok_vse and r.returncode == 0
    if "--proved" not in sys.argv:
        print("\nNáhled, nic se nezměnilo. Potvrď s uživatelem a spusť znovu s --proved.")
    sys.exit(0 if ok_vse else 1)


if __name__ == "__main__":
    main()
