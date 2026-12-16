#!/usr/bin/env python3
"""Kontrola konzistence dat rodokmenu. Spouštějte po každé větší změně a před stavbou webu.

Použití: kontrola.py
Vypíše CHYBY (rozbijí web nebo jsou věcně špatně), UPOZORNĚNÍ (něco chybí, doplnit) a INFORMACE (stav, nic opravovat).
Návratový kód 1, pokud jsou chyby.
"""
import datetime, glob, json, os, re, sys, unicodedata
if sys.argv[1:2] in (["-h"], ["--help"]):   # nápověda místo pádu
    sys.exit(__doc__.strip())
try:
    import podminky   # podmínky portálů; bez něj se výřezy neposuzují
except ImportError:
    podminky = None
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def jload(name, default):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8-sig")) if os.path.exists(p) else default


DATUM_TOKEN = re.compile(r"^(?:asi|≈\S*|cca|kolem|před|po|mezi|od|a|do|[\d./–?-]+,?|(?:leden|ledna|únor|února|březen|"
                         r"března|duben|dubna|květen|května|červen|června|červenec|července|srpen|srpna|září|říjen|"
                         r"října|listopad|listopadu|prosinec|prosince),?)$")
PREDLOZKY = {"nad", "pod", "u", "v", "ve", "na", "při", "za", "pri", "an", "der", "bei", "im", "am", "ob", "in"}
_SLOVO = "[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽÄÖÜ][a-záčďéěíňóřšťúůýžäöüß]+"
OBEC_RE = re.compile(rf"(?:\b(?i:v|ve|z|ze|na|u)\s+|[*†×]\s*[\d.\s]*\d\s+)"
                     rf"((?:{_SLOVO[:-1]}*(?:[áéíý]|[éíý]m|[ýí]ch|ého|ou)\s+)?{_SLOVO})")   # „Nové Vsi“, „Vysokém Mýtě“


def slova_obce(fakty):
    """Slova z faktů, která vypadají jako obec (po „v/z/na/u“ nebo po datu u */†/×): ukáže, jestli chybí obec, nebo tvar."""
    return list(dict.fromkeys(OBEC_RE.findall(" ".join(fakty))))[:4]


STAVY_DOMU = ("doc", "lit", "prob", "fam", "unk")


def _rok(x):
    m = re.search(r"\b(\d{4})\b", str(x or ""))
    return int(m.group(1)) if m else None


def soukromi_obyvatele(o):
    """Obyvatel posledních ~100 let s podrobnostmi (`f`) je možná žijící, nebo jeho děti ano (reference/soukromi.md).
    Kdo zemřel před 30+ lety a narození uvedené nemá, se nehlásí: úmrtní zápis je po 30 letech veřejný
    (reference/matriky.md) a `y` bez „*“ nemusí být rok narození. Původ: kontrola.py z vzoha/dejiny-domu-skill (eb7e19c)."""
    fakta = [str(x) for x in (o.get("f") or []) if x]
    if not fakta:
        return None
    rok, dnes = re.compile(r"\b(1[89]\d\d|20\d\d)\b"), datetime.date.today().year
    hranice = dnes - 100

    def rok_faktu(znak):
        return next((int(m.group(1)) for x in fakta if x.strip().startswith(znak) and (m := rok.search(x))), None)
    narozen, zemrel = rok_faktu("*"), rok_faktu("†")
    if narozen is None and zemrel is not None and zemrel <= dnes - 30:
        return None
    roky = [narozen] if narozen else [int(y) for y in rok.findall(str(o.get("y", "")) + " " + " ".join(fakta))]
    if roky and min(roky) >= hranice:
        return f"narozen(a) po {hranice} a má podrobnosti – žijící lidé jen se souhlasem (reference/soukromi.md)"
    return None


def kontrola_domu(ns, P, keys):
    """Kontrola data/domy.py (skill rodokmen:dum): (chyby, upozornění, citované zápisy).
    Pole `os` u držitele a obyvatele je číslo osoby v data/osoby.py a musí tam existovat."""
    err, warn, cited = [], [], set()
    OBEC, D = ns.get("OBEC", {}), ns.get("D", {})
    if not OBEC.get("nazev"):
        warn.append("domy.py: OBEC nemá název")

    def poloha(kde, x):
        lat, lon = x.get("lat"), x.get("lon")
        if lat is None and lon is None:
            return
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (lat, lon)):
            err.append(f"{kde}: lat a lon musí být obě čísla (je {lat!r}, {lon!r})")
        elif not (-90 <= lat <= 90 and -180 <= lon <= 180):
            err.append(f"{kde}: poloha {lat}, {lon} není na Zemi (prohozené lat a lon?)")
        elif not (48.5 <= lat <= 51.1 and 12.0 <= lon <= 18.9):
            warn.append(f"{kde}: poloha {lat}, {lon} je mimo Česko – je to záměr?")

    def polozka(kde, x, nazev="text"):
        st = x.get("st", "unk")
        if st not in STAVY_DOMU:
            err.append(f"{kde}: neznámý stav '{st}' (povolené: {', '.join(STAVY_DOMU)})")
        for r in x.get("r", []):
            cited.add(r)
            if r not in keys:
                err.append(f"{kde} cituje neexistující zápis '{r}'")
        if st == "doc" and not x.get("r"):
            warn.append(f"{kde} ({str(x.get(nazev, ''))[:50]}) je 'doc', ale necituje žádný zápis")
        if st == "lit" and not (x.get("zdroj") or x.get("note") or x.get("r")):
            warn.append(f"{kde} ({str(x.get(nazev, ''))[:50]}) je 'lit' – doplň 'zdroj' (kniha, strana)")
        if x.get("os") is not None:
            o = x["os"]
            if isinstance(o, bool) or not isinstance(o, int):
                err.append(f"{kde}: 'os' má být číslo osoby v data/osoby.py (je {o!r})")
            elif o not in P:
                err.append(f"{kde}: 'os' {o} – osoba {o} v data/osoby.py není")

    poloha("OBEC", OBEC)
    for i, e in enumerate(ns.get("OBEC_UDALOSTI", [])):
        if _rok(e.get("rok")) is None:
            warn.append(f"událost obce č. {i + 1}: rok bez letopočtu – na webu se zařadí na konec")
        polozka(f"událost obce {e.get('rok')}", e)
    for cp, d in D.items():
        if not isinstance(cp, str):
            err.append(f"dům {cp!r}: klíč domu piš jako text (\"30\"), ne číslo")
        if d.get("st", "unk") not in STAVY_DOMU:
            err.append(f"dům {cp}: neznámý stav '{d.get('st')}'")
        for e in d.get("udalosti", []):
            polozka(f"dům {cp}, událost {e.get('rok')}", e)
        for o in d.get("drzitele", []):
            polozka(f"dům {cp}, držitel {o.get('n')}", o, "n")
            od, do = _rok(o.get("od")), _rok(o.get("do"))
            if not (o.get("od") or o.get("do")):
                warn.append(f"dům {cp}, držitel {o.get('n')}: chybí 'od' i 'do'")
            elif od and do and od > do:
                err.append(f"dům {cp}, držitel {o.get('n')}: 'od' {o['od']} je po 'do' {o['do']} (prohozené?)")
        for o in d.get("obyvatele", []):
            polozka(f"dům {cp}, obyvatel {o.get('n')}", o, "n")
            roky = [int(y) for y in re.findall(r"\d{4}", str(o.get("y", "")))]
            if len(roky) >= 2 and roky[0] > roky[-1]:
                err.append(f"dům {cp}, obyvatel {o.get('n')}: roky {o['y']} jsou pozpátku")
            if c := soukromi_obyvatele(o):
                warn.append(f"SOUKROMÍ (dům {cp}, {o.get('n')}): {c}")
        if d.get("lat") is None and d.get("lon") is None:
            warn.append(f"dům {cp}: nemá polohu (tools/mista.py ruian \"Osada {cp}\" nebo z mapy, zapiš lat/lon)")
        else:
            poloha(f"dům {cp}", d)
    return err, warn, cited


HISTORIE = re.compile(r"odstraněn|zrušen|nahrazen|nahradil|smazán", re.I)


def chybejici_nastroje():
    """Jména `něco.py` v textech projektu (data/STAV.md, todo.md, docs/todo.md), která nejsou v tools/, v data/ ani mezi pomocnými skripty v pracovni/ –
    po aktualizaci tam zůstávají přejmenované nástroje (omezovac.py → slusne.py). → [(soubor, jméno)]"""
    tools = os.path.join(ROOT, "tools")
    znama = {f for d in (tools, DATA) if os.path.isdir(d) for f in os.listdir(d)}
    for vzor in ("*.py", "*/*.py", "*/*/*.py"):   # pomocný skript zmíněný v textu bez cesty (pracovni/pom_x/x_norm.py)
        znama.update(os.path.basename(c) for c in glob.glob(os.path.join(ROOT, "pracovni", vzor)))
    znama.add("novy_projekt.py")   # je jen ve skillu, do projektu se nekopíruje (aktualizace se spouští ze skillu)
    try:   # historická jména, která uživatel v textu nechává: data/web.json → "nastroje_historie": ["trebon.py"]
        hist = json.load(open(os.path.join(DATA, "web.json"), encoding="utf-8-sig")).get("nastroje_historie")
        znama.update(hist if isinstance(hist, list) else [])
    except (OSError, ValueError, AttributeError):
        pass
    nalezy = []
    for rel in ("data/STAV.md", "todo.md", "docs/todo.md"):
        cesta = os.path.join(ROOT, *rel.split("/"))
        if not os.path.exists(cesta):
            continue
        text = open(cesta, encoding="utf-8-sig").read()
        text = re.sub(r"~~.*?~~", " ", text)   # přeškrtnuté = vyřízené
        text = "\n".join(l for l in text.split("\n") if not HISTORIE.search(l))   # „odstraněn“ atd. je historie, ne odkaz
        for jmeno in sorted(set(re.findall(r"(?<![\w./-])([A-Za-z][\w]*\.py)\b", text))):
            if jmeno not in znama:
                nalezy.append((rel, jmeno))
    return nalezy


STAV_MAX = 25_000   # bajtů; odhad z praxe: uklizený STAV.md měl 12 kB, neuklizený po sedmi týdnech 106 kB
ZAZNAM_STAVU = re.compile(r"(?m)^[\s*#>-]*Stav (?:k )?(?:\d{4}-\d{2}-\d{2}|\d{1,2}\. ?\d{1,2}\. ?\d{4})")


def kontrola_stavu():
    """Upozornění: data/STAV.md se čte celý na začátku každé konverzace, starší stavy patří do data/STAV_archiv.md."""
    cesta = os.path.join(DATA, "STAV.md")
    if not os.path.exists(cesta):
        return []
    velikost = os.path.getsize(cesta)
    stavu = len(ZAZNAM_STAVU.findall(open(cesta, encoding="utf-8-sig").read()))
    duvody = ([f"má {velikost // 1000} kB"] if velikost > STAV_MAX else []) + ([f"má {stavu} záznamy „Stav <datum>“"] if stavu > 1 else [])
    return [f"data/STAV.md {' a '.join(duvody)} – nech jen poslední stav, starší přesuň doslova do data/STAV_archiv.md "
            "(reference/data.md, „Úklid STAV.md“)"] if duvody else []


KNIHY = "knihy"   # celé knihy; stejný název drží zarad.py a novy_projekt.py


def kontrola_knih(svazky):
    """Upozornění: kniha *_manual ještě v pracovni/, svazek `upload: manual` bez složky v knihy/."""
    def manual(kde):
        d = os.path.join(ROOT, kde)
        return sorted(n for n in os.listdir(d) if n.endswith("_manual") and os.path.isdir(os.path.join(d, n))) \
            if os.path.isdir(d) else []
    v_knihach, v_pracovni = manual(KNIHY), manual("pracovni")

    def ma_slozku(k, jmena):   # ARON: klíč = 8 znaků apu, složka aron_<apu8>_…
        return any(n.startswith(k + "_") or n.startswith(f"aron_{k}_") for n in jmena)
    out = []
    if v_pracovni:
        out.append(f"{len(v_pracovni)} knih je ještě v pracovni/ (např. {', '.join(v_pracovni[:3])}) – patří do {KNIHY}/; "
                   "přesune je aktualizace projektu (novy_projekt.py), novou knihu zarad.py")
    bez = sorted(k for k, v in svazky.items() if isinstance(v, dict) and v.get("upload") == "manual"
                 and not ma_slozku(k, v_knihach) and not ma_slozku(k, v_pracovni))
    if bez:
        out.append(f"{len(bez)} svazků s upload: manual nemá složku v {KNIHY}/ ({', '.join(bez[:5])}{' …' if len(bez) > 5 else ''}) "
                   "– snímky smazané (jdou stáhnout znovu), nebo kniha leží jinde?")
    return out


# Stopy práce, které čtenáři webu nic neřeknou: cesty projektu, skripty a soubory dat, poznámka „na web ne…“.
# Původ: kontrola.py z vzoha/dejiny-domu-skill (eb7e19c); u nás navíc osoby a boční příbuzní z osoby.py.
PRACOVNI_STOPA = re.compile(r"(?<![\w/.])(?:pracovni|zdroje|vyrezy|tools|data)/|~/|/home/|\b[\w-]+\.(?:py|json)\b|\bna web ne\w*",
                            re.I)


def pracovni_stopy(text):
    """Pracovní poznámky v textu, který jde na web (mimo <!-- … --> a mimo webové adresy)."""
    text = re.sub(r"https?://\S+", "", re.sub(r"<!--.*?-->", "", str(text or ""), flags=re.S))
    return sorted({m.group(0) for m in PRACOVNI_STOPA.finditer(text)})


def texty_webu(P, SIDE, D):
    """(kde, text) všeho, co export dá na web jako text: příběhy, deník, archivní dotazy, zajímavosti, fakta
    a poznámky osob a bočních příbuzných, poznámky domů, držitelů, obyvatel a událostí."""
    pribehy = sorted(fn for fn in (os.listdir(DATA) if os.path.isdir(DATA) else ())
                     if re.fullmatch(r"pribeh(_[a-z0-9-]+)?\.md", fn))
    for fn in pribehy + ["research_log.md", "archivni_dotazy.md", "zajimavosti.md", "novinky.md"]:
        if os.path.exists(os.path.join(DATA, fn)):
            yield fn, open(os.path.join(DATA, fn), encoding="utf-8-sig").read()
    for k, p in P.items():
        if isinstance(p, dict):
            yield f"osoby.py osoba {k}", " ".join(map(str, p.get("f", []))) + " " + str(p.get("note") or "")
    for s in SIDE:
        if isinstance(s, dict):
            yield f"osoby.py boční příbuzný {s.get('n')}", s.get("t", "")
    for cp, d in D.items():
        if not isinstance(d, dict):
            continue
        yield f"domy.py dům {cp}", d.get("note", "")
        for pole in ("drzitele", "obyvatele", "udalosti"):
            for x in d.get(pole, []):
                if isinstance(x, dict):
                    yield f"domy.py dům {cp} {pole} {x.get('n') or x.get('rok') or ''}".rstrip(), x.get("note", "")


def tvary_jmena(jmeno):
    """1. a 2. pád křestního jména (Jan → jan, jana; Anna → anny; Marie → marie) – stačí na hrubé porovnání."""
    j = jmeno.lower()
    return {j, j + "a", j[:-1] + "y", j[:-1] + "i", j[:-1] + "e"} if len(j) > 2 else {j}


def dite_predka(s, P):
    """Text bočního příbuzného „Syn Jana…“, kde Jan je předek k: vazba je nejspíš špatně (k = předek, jehož je
    sourozencem). Vrátí úryvek, nebo None. Převzato z sarsonj/rodokmen-skill, PR #89 (commit efdb929, upstream #68)."""
    k = s.get("k")
    jmeno = (P.get(k, {}).get("n") or "").split() if isinstance(P.get(k), dict) else []
    m = re.search(r"\b(syn|dcera|dítě)\s+(\w+)", str(s.get("t") or ""), re.I)
    if not jmeno or not m or k == 1:
        return None
    return m.group(0) if m.group(2).lower() in tvary_jmena(jmeno[0]) else None


def main():
    err, warn, info = [], [], []
    ns = {}
    domy = {}
    jen_dum = not os.path.exists(os.path.join(DATA, "osoby.py")) and os.path.exists(os.path.join(DATA, "domy.py"))
    try:
        if not jen_dum:   # projekt jen s dějinami domu (bez rodokmenu) osoby.py mít nemusí
            exec(open(os.path.join(DATA, "osoby.py"), encoding="utf-8-sig").read(), ns)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"CHYBA: data/osoby.py nejde načíst: {e}")
    if os.path.exists(os.path.join(DATA, "domy.py")):
        try:
            exec(open(os.path.join(DATA, "domy.py"), encoding="utf-8").read(), domy)
        except Exception as e:  # noqa: BLE001
            sys.exit(f"CHYBA: data/domy.py nejde načíst: {e}")
    P, SIDE, LINES, SAME = ns.get("P", {}), ns.get("SIDE", []), ns.get("LINES", {}), ns.get("SAME", {})
    zaz = jload("zaznamy.json", [])
    svazky, prep, hl = jload("svazky.json", {}), jload("prepisy.json", {}), jload("zvyrazneni.json", {})
    keys = [z.get("klic") for z in zaz]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        err.append(f"zápisy se stejným klíčem: {sorted(dup)}")
    keys = set(keys)
    # indexy knih (data/indexy/<klíč svazku>.tsv, tools/indexy.py): klíč musí být ve svazky.json, záhlaví a snímky v pořádku
    for cesta in sorted(glob.glob(os.path.join(DATA, "indexy", "*.tsv"))):
        ik = os.path.basename(cesta)[:-4]
        radky = [r.rstrip("\n").split("\t") for r in open(cesta, encoding="utf-8") if r.strip()]
        if ik not in svazky:
            err.append(f"index data/indexy/{ik}.tsv: klíč '{ik}' není v data/svazky.json")
        if not radky or radky[0] != ["snimek", "datum", "typ", "obec", "osoby", "ostatni", "jistota", "cetl", "odkaz", "strana", "kniha"]:
            err.append(f"index data/indexy/{ik}.tsv: chybí nebo nesedí záhlaví (viz tools/indexy.py --help)")
            continue
        mx = svazky.get(ik, {}).get("snimku")
        for i, r in enumerate(radky[1:], 2):
            r += [""] * (11 - len(r))
            if r[2] not in ("N", "O", "Z", "I") or not r[0].isdigit() or not r[4] or r[6] not in ("vysoká", "střední", "nízká"):
                err.append(f"index data/indexy/{ik}.tsv, řádek {i}: typ N/O/Z/I, číselný snímek, osoby a jistota (vysoká/střední/nízká) jsou povinné")
            elif mx and int(r[0]) > int(mx):
                warn.append(f"index data/indexy/{ik}.tsv, řádek {i}: snímek {r[0]} je za koncem svazku ({mx})")
    # evidence písmen rejstříku (data/indexy/<klíč>.pismena.json, indexy.py mapa/prepsano)
    for cesta in sorted(glob.glob(os.path.join(DATA, "indexy", "*.pismena.json"))):
        ik = os.path.basename(cesta)[:-len(".pismena.json")]
        if ik not in svazky:
            err.append(f"index data/indexy/{ik}.pismena.json: klíč '{ik}' není v data/svazky.json")
        try:
            p = json.load(open(cesta, encoding="utf-8"))
            if not isinstance(p, dict) or not all(isinstance(v, dict) and re.fullmatch(r"\d+-\d+(,\d+-\d+)*", str(v.get("snimky", ""))) for v in p.values()):
                raise ValueError
        except ValueError:
            err.append(f"index data/indexy/{ik}.pismena.json: není ve tvaru {{písmeno: {{snimky: od-do[,od-do]}}}} (zapisuj přes tools/indexy.py mapa)")
    # celé knihy patří do knihy/ (mimo git, úklid pracovni/ se jí nedotkne); jen upozornění – snímky jdou stáhnout znovu
    warn += kontrola_knih(svazky)
    warn += kontrola_stavu()

    cited_domy = set()
    if domy:
        e_d, w_d, cited_domy = kontrola_domu(domy, P, keys)
        err += e_d
        warn += w_d
    if 1 not in P and not jen_dum:
        err.append("chybí osoba 1 (výchozí osoba rodokmenu)")
    for k, p in P.items():
        if not isinstance(k, int) or k < 1:
            err.append(f"osoba {k!r}: číslo musí být kladné celé číslo")
            continue
        if k > 1 and k // 2 not in P and k not in SAME:
            warn.append(f"osoba {k} ({p.get('n')}): v rodokmenu chybí její dítě {k // 2} – je číslo správně?")
        st = p.get("st", "unk")
        if st not in ("doc", "prob", "fam", "mh", "unk"):
            err.append(f"osoba {k}: neznámý stav '{st}'")
        for r in p.get("r", []):
            if r not in keys:
                err.append(f"osoba {k} ({p.get('n')}) cituje neexistující zápis '{r}'")
        if st == "doc" and not p.get("r"):
            warn.append(f"osoba {k} ({p.get('n')}) je 'doc' (doloženo), ale necituje žádný zápis")
    for s in SIDE:
        if s.get("k") not in P:
            err.append(f"boční příbuzný '{s.get('n')}' patří k neexistující osobě {s.get('k')}")
        for r in s.get("r", []):
            if r not in keys:
                err.append(f"boční příbuzný '{s.get('n')}' cituje neexistující zápis '{r}'")
        if not (s.get("t") or "").strip():
            warn.append(f"boční příbuzný '{s.get('n')}' nemá text (t) – na webu bude jen jméno")
        rodic = dite_predka(s, P)
        if rodic:
            k = s["k"]
            warn.append(f"boční příbuzný '{s.get('n')}': text „{rodic}“ zní jako dítě předka {k} ({P[k].get('n')}), ale k "
                        f"znamená předka, jehož je SOUROZENCEM – na webu by vyšel jako jeho bratr/sestra. Dítě předka {k} "
                        f"patří ke k={k // 2}" + (" (výchozí osoba)" if k // 2 == 1 else "") + ".")
    for a, c in SAME.items():
        if c not in P:
            err.append(f"SAME: {a} -> {c}, ale osoba {c} neexistuje")
        elif not P[c].get("n") or P[c]["n"] in ("?",) or P[c]["n"].startswith(("otec neuveden", "matka neuvedena")):
            err.append(f"SAME: {a} -> {c}, ale osoba {c} je zástupná (bez jména) – alias musí ukazovat na skutečnou osobu")
    for k in LINES:
        if k not in range(8, 16):
            err.append(f"LINES: rod {k} – rody mají čísla 8 až 15 (pradědečci a prababičky)")
    nazvy = {}
    for k, v in sorted(LINES.items()):
        nazvy.setdefault(str(v[0]).strip().lower(), []).append(k)
    for n, ks in nazvy.items():
        if len(ks) > 1:
            err.append(f"LINES: rody {', '.join(map(str, ks))} mají stejný název „{LINES[ks[0]][0]}“ – rozliš je "
                       "(např. „Novákové z Holic“ a „Novákové z Chrudimi“), web by je jinak nerozlišil")
    for d in jload("dokumenty.json", []):
        if isinstance(d, dict) and not (d.get("popis") or "").strip():
            warn.append(f"dokument {d.get('img')} nemá popis – na webu bude bez popisku")
        if isinstance(d, dict) and "verejne" in d and not isinstance(d["verejne"], bool):
            err.append(f"dokument {d.get('img')}: verejne = {d['verejne']!r} – má být true nebo false "
                       f"(na web bez přihlášení teď nepůjde)")
        if isinstance(d, dict) and d.get("img") and not os.path.exists(os.path.join(ROOT, "vyrezy", d["img"] + ".jpg")):
            warn.append(f"dokument {d.get('img')}: chybí vyrezy/{d['img']}.jpg – na webu se nezobrazí "
                        "(originál z dokumenty/ zmenši do vyrezy/, reference/data.md)")
    for i, x in enumerate(ns.get("ISSUES", [])):
        if not (isinstance(x, str) or (isinstance(x, (tuple, list)) and len(x) == 2
                                       and all(isinstance(y, str) for y in x))):
            err.append(f"ISSUES[{i}]: má být text, nebo dvojice (\"Otázka\", \"Stav…\"), ne {type(x).__name__} "
                       f"{str(x)[:60]} – export webu by na tom spadl")
    for i, h in enumerate(ns.get("HYPOTEZY", [])):
        if not isinstance(h, dict):
            err.append(f"HYPOTEZY[{i}]: má být dict(rod=…, nadpis=…, text=…, polozky=[…], zaznamy=[…]), ne "
                       f"{type(h).__name__} {str(h)[:60]} – na webu by se nezobrazila (reference/data.md)")
        elif any(not (isinstance(x, (tuple, list)) and len(x) == 2) for x in h.get("polozky", [])):
            err.append(f"HYPOTEZY[{i}]: každá položka v „polozky“ má být dvojice (\"jméno\", \"text\") – export by spadl")
    for k, t in jload("prepisy.json", {}).items():
        if not isinstance(t, dict):
            err.append(f"prepisy.json „{k}“: má být {{\"orig\": …, \"cs\": …}}")
            continue
        nezname = sorted(set(t) - {"orig", "cs"})
        if nezname:
            warn.append(f"prepisy.json „{k}“: neznámý klíč {', '.join(nezname)} – web čte jen „orig“ (přepis) "
                        "a „cs“ (překlad), text se nezobrazí")
        if not str(t.get("orig") or "").strip():
            warn.append(f"prepisy.json „{k}“: chybí přepis originálu („orig“) – na webu bude prázdný")
        if not str(t.get("cs") or "").strip():
            warn.append(f"prepisy.json „{k}“: chybí překlad („cs“)")

    cited = (cited_domy | {r for p in P.values() for r in p.get("r", [])} | {r for s in SIDE for r in s.get("r", [])}
             | {r for h in ns.get("HYPOTEZY", []) if isinstance(h, dict) for r in h.get("zaznamy", [])})
    for z in zaz:
        k = z.get("klic", "?")
        for f in ("klic", "druh", "datum", "nazev", "shrnuti"):
            if not z.get(f):
                err.append(f"zápis {k}: chybí pole '{f}'")
        if z.get("svazek") and z["svazek"] not in svazky:
            err.append(f"zápis {k}: svazek '{z['svazek']}' není v data/svazky.json")
        if z.get("ukazka"):   # vymyšlený zápis ukázkové rodiny – nemá snímek ani přepis
            continue
        sv = svazky.get(z.get("svazek", ""))
        if not z.get("odkaz") and not (sv or {}).get("url") and not (sv and not sv.get("portal")):
            # svazek bez „portal“ = doklad od rodiny nebo z badatelny, online odkaz nemá
            warn.append(f"zápis {k}: chybí odkaz na snímek (pole 'odkaz')")
        if z.get("svazek") and not z.get("snimek"):
            warn.append(f"zápis {k}: chybí číslo snímku (pole 'snimek') – bez něj se zápis ve svazku znovu nenajde")
        if not os.path.exists(os.path.join(ROOT, "vyrezy", k + ".jpg")):
            warn.append(f"zápis {k}: chybí výřez vyrezy/{k}.jpg")
        else:
            if k not in hl:
                warn.append(f"zápis {k}: chybí rámeček (tools/ramecek.py)")
            h = podminky.hlaska_obrazku(ROOT, k) if podminky else None
            if h:
                warn.append(f"zápis {k}: výřez na veřejný web – {h}")
        if k not in prep:
            warn.append(f"zápis {k}: chybí přepis a překlad v data/prepisy.json")
        if k not in cited:
            warn.append(f"zápis {k}: necituje ho žádná osoba ani dům (doplnit do 'r')" if domy else
                        f"zápis {k}: necituje ho žádná osoba (doplnit do 'r' u osoby nebo bočního příbuzného)")

    znamy = [k for k in range(8, 16) if P.get(k, {}).get("st") in ("doc", "prob")]
    chybi = [f"{k} ({P[k].get('n', '?')})" for k in znamy if k not in LINES]
    if chybi:   # bez LINES web neukáže rody ani barvy ve vějíři
        warn.append(f"LINES: chybí rod pro {', '.join(chybi)}"
                    " – jakmile znáš pradědečky a prababičky (8–15), vyplň v data/osoby.py LINES (reference/data.md)")

    mista = jload("mista.json", {})
    vzory = []
    for n, e in mista.items():
        try:
            vzory += [re.compile(e.get("re") or re.escape(n))] if "lat" in e else []
        except re.error:   # špatný výraz hlásí kontrola míst níž
            pass
    bez_mista = [k for k, p in sorted(P.items()) if isinstance(k, int) and p.get("st") == "doc" and p.get("f")
                 and not any(rx.search(" ".join(p["f"])) for rx in vzory)]
    if bez_mista:   # mapa na webu ukáže jen obce z data/mista.json
        ukazka = ", ".join(f"{k} {P[k].get('n', '?')}" + (f" [{', '.join(s)}]" if (s := slova_obce(P[k]["f"])) else "")
                           for k in bez_mista[:3])
        warn.append(f"mapa: {len(bez_mista)} doložených předků nemá v údajích žádnou obec z data/mista.json (např. {ukazka})"
                    " – přidej jejich obce: tools/mista.py pridej \"Obec\", pak tools/mista.py")

    def kmeny(s):   # první 4 písmena slov bez diakritiky; text v závorce se nepočítá
        s = "".join(c for c in unicodedata.normalize("NFD", re.sub(r"\(.*?\)", "", s).lower())
                    if not unicodedata.combining(c))
        return {w[:4] for w in re.findall(r"[a-z]{3,}", s)}

    obce = []   # všechny platné výrazy obcí, i bez souřadnic (vzory výš jsou jen obce na mapě)
    for n, e in mista.items():
        try:
            obce.append(re.compile(e.get("re") or re.escape(n)))
        except re.error:
            pass

    def bez_obce(f):   # „× 1950 Holice Karel Hrubý“ → bez obce hned za datem (Holice ≠ Holický), jméno zůstane
        i = re.match(r"×[\s\d.,?/–-]*", f).end()
        for rx in obce:
            m = rx.match(f, i)
            if m and m.end() > i:
                return f[:i] + " " + f[re.compile(r"\w*").match(f, m.end()).end():]
        return f

    def neznamy(p):   # jako placeholder() v export_web.py
        return p.get("n", "").startswith(("otec neuveden", "matka neuvedena")) or p.get("n", "") in ("", "?")

    # vazba na původní strom (ged/uid z ged_import.py) – pro sloučení s MyHeritage (ged_export.py --rozdil)
    gedy = {}
    for k, p in P.items():
        g = p.get("ged")
        if g is None:
            continue
        if not isinstance(g, str) or not re.fullmatch(r"@[^@\s]+@", g):
            err.append(f"osoba {k}: ged {g!r} není ID osoby z GEDCOM (tvar @I123@)")
            continue
        gedy.setdefault(g, []).append(k)
    for g, ks in gedy.items():
        hlavni = {SAME.get(k, k) for k in ks}
        if len(hlavni) > 1:
            warn.append(f"osoby {', '.join(map(str, sorted(ks)))} mají stejné ged {g} – jde o tutéž osobu (pak SAME), "
                        "nebo je jedno ID špatně")
    if gedy:
        bez = sorted(k for k, p in P.items() if isinstance(k, int) and k not in SAME and not neznamy(p) and not p.get("ged"))
        if bez:
            info.append(f"{len(bez)} osob bez vazby na původní strom (ged) – nově zjištěné, při sloučení s MyHeritage "
                        f"budou nové osoby: {', '.join(map(str, bez[:20]))}{' …' if len(bez) > 20 else ''}")
    bez_carky, mimo_mista = [], []
    for k, p in P.items():   # sňatek „× Jméno“ má jmenovat partnera na sousedním čísle (k ^ 1, SAME vzít v úvahu)
        satky = [kmeny(bez_obce(f)) for f in p.get("f", []) if isinstance(f, str) and f.startswith("×")]
        satky = [s for s in satky if s]
        if not isinstance(k, int) or not satky:
            continue
        kandidati = {k ^ 1} | {a ^ 1 for a, c in SAME.items() if c == k and isinstance(a, int)}
        partneri = {sp for sp in {SAME.get(sp, sp) for sp in kandidati} if sp in P and not neznamy(P[sp])}
        if partneri and not any(kmeny(P[sp].get("n", "")) & s for sp in partneri for s in satky):
            sp = min(partneri)
            warn.append(f"osoba {k} ({p.get('n')}): žádný sňatek (×) nejmenuje partnera {sp} ({P[sp].get('n')})"
                        " – patří sňatek k této osobě, je číslo správně?")
        jmena = set().union(*(kmeny(P[sp].get("n", "")) for sp in partneri)) if partneri else set()
        for f in p.get("f", []):   # „× 1919 Ústí nad Orlicí Josefa Pokorná“ → čárka mezi místem a partnerem
            if not (isinstance(f, str) and f.startswith("×")):
                continue
            usek = re.sub(r"\(.*?\)", "", f[re.match(r"×[\s\d.,?/–-]*", f).end():]).split(",")[0].split(";")[0]
            usek = re.sub(r"(?<!\w)(?:čp\.|č\.\s?p\.|č\.)\s*\d+[\w/]*", " ", usek)
            slova = usek.split()
            i = next((j for j, w in enumerate(slova) if kmeny(w) & jmena), None)
            if i:
                bez_carky.append(f"{k}: „{f}“ → „… {' '.join(slova[:i])}, {' '.join(slova[i:])}“")
            misto = " ".join(slova[:i] if i is not None else slova)
            # místo sňatku, které export nenajde v mista.json: obec doplnit, nebo je v „místě“ jméno („Řetová Dorota, …“)
            if misto and misto[:1].isupper() and not any(rx.search(misto) for rx in obce):
                mimo_mista.append(f"{k}: „{f}“ (místo „{misto}“)")
    if bez_carky:
        warn.append(f"{len(bez_carky)} sňatků bez čárky mezi místem a partnerem (do exportu GEDCOM by se jméno mohlo "
                    "dostat do místa) – oprav v data/osoby.py na „× datum místo, partner“: " + "; ".join(bez_carky[:5])
                    + (" …" if len(bez_carky) > 5 else ""))
    if mimo_mista:
        warn.append(f"{len(mimo_mista)} sňatků s místem, které není v mista.json – web ho nedá na mapu a export GEDCOM "
                    "ho nepozná (bez čárky místo vynechá, s čárkou vezme text, jak je). Je-li to obec, přidej ji "
                    "(mista.py pridej); je-li v místě jméno nebo jiný text, přepiš fakt na „× datum obec, partner“ "
                    "(nejasné se zeptej uživatele): " + "; ".join(mimo_mista[:8]) + (" …" if len(mimo_mista) > 8 else ""))
    doplnky = []   # „† 1944 Holice tuberkulóza“ → „† 1944 Holice, tuberkulóza“ (doplněk za místem vždy za čárkou)
    for k, p in P.items():
        for f in p.get("f", []):
            if not (isinstance(f, str) and f[:1] in "*†"):
                continue
            tokeny = f[1:].split()
            i = 0
            while i < len(tokeny) and DATUM_TOKEN.match(tokeny[i]):
                i += 1
            if i and tokeny[i - 1].endswith(","):
                continue                                   # „* 1890, nemanželský“ – bez místa
            usek = re.split(r",|;|\s[–—]\s(?=[a-záčďéěíňóřšťúůýž])", re.sub(r"\(.*?\)", " ", " ".join(tokeny[i:])))[0]
            usek = re.sub(r"(?<!\w)(?:čp\.|č\.\s?p\.|č\.)\s*\d+[\w/]*", " ", usek)
            slova = usek.split()
            if len(slova) < 2:
                continue
            # doplněk = první slovo s malým písmenem za názvem obce, které není předložka („Holice tuberkulóza“,
            # ne „Ústí nad Orlicí“ ani „v Holicích“); víceslovné obce mají další slova velkým písmenem
            c = next((j for j, w in enumerate(slova) if w[:1].isupper()), None)
            j = next((j for j, w in enumerate(slova) if c is not None and j > c and w[:1].islower()
                      and (w not in PREDLOZKY or j + 1 == len(slova) or slova[j + 1][:1].islower())), None)
            if j is None:
                continue
            misto, zbytek = " ".join(slova[:j]), slova[j:]
            if zbytek and not all(w.isdigit() for w in zbytek):
                doplnky.append(f"{k}: „{f}“ → „… {misto}, {' '.join(zbytek)}“")
    if doplnky:
        warn.append(f"{len(doplnky)} faktů (*, †) s doplňkem za místem bez čárky (v exportu GEDCOM by u obce mimo "
                    "mista.json skončil v místě) – oprav v data/osoby.py na „* datum místo, doplněk“: " + "; ".join(doplnky[:5])
                    + (" …" if len(doplnky) > 5 else ""))

    # Číslo domu v zápisu: za „čp.“, „č.“, „čís.“, „No“, „N.“, „N°“, „Nro“, „Nr.“, „Haus“, „domu“, v poli „[Dům] …“
    # nebo hned za obcí z mista.json („z Břilic 23“). Datum („5. 1. 1767“, „23. února“, „9. 9bris“), věk, rok
    # ani číslo zápisu, strany či snímku („zápis č. 23“) dům nedokládají.
    mesic = (r"ledna|února|března|dubna|května|června|července|srpna|září|října|listopadu|prosince|"
             r"jänner|januar|feber|februar|märz|april|mai|juni|juli|august|september|oktober|october|november|"
             r"dezember|december|januarii|februarii|martii|aprilis|maii|junii|julii|augusti|septembris|octobris|"
             r"novembris|decembris|[7-9x]bris|10bris|jan|feb|mär|apr|aug|sept?|okt|oct|nov|dez|dec")
    ne_datum = rf"(?!\d|\.\s*(?:\d|(?:{mesic})(?![^\W\d_])))"
    za_cislo = r"(\d+)" + ne_datum
    s_predponou = re.compile(r"(?<![^\W\d_])(?:čp|čís|č|nro|nr|no|n°|n|haus|dům|domu|domě)\.?\s*" + za_cislo, re.I)
    pole_domu = re.compile(r"\[[^\]\n]*(?:dům|domu|haus)[^\]\n]*\]([^\n|\[]*)", re.I)
    po_obci = re.compile(r"\w*,?\s+(\d{1,3})" + ne_datum, re.I)   # číslo hned za obcí, ne rok
    ne_dum = re.compile(r"(?<![^\W\d_])(?:zápis\w*|záznam\w*|stran\w*|str|list\w*|fol|folio|sním\w*|sn|pag)\.?\s*$",
                        re.I)

    def cisla_domu(t):   # každé pole zvlášť, aby se pole „[Dům]“ nepřelilo do dalšího textu
        cisla = {m.group(1) for m in s_predponou.finditer(t) if not ne_dum.search(t[max(0, m.start() - 12):m.start()])}
        cisla |= {c for v in pole_domu.findall(t) for c in re.findall(r"(?<!\d)" + za_cislo, v, re.I)}
        for rx in obce:   # výraz obce se jen hledá, do jiných výrazů se nevkládá (vlastní příznaky a skupiny)
            for m in rx.finditer(t):
                c = po_obci.match(t, m.end())
                if c and m.end() > m.start():
                    cisla.add(c.group(1))
        return cisla
    cisla_zaz = {z.get("klic"): cisla_domu(str(z.get("shrnuti", ""))) | cisla_domu(str(z.get("nazev", ""))) for z in zaz}
    ukazka_zaz = {z.get("klic") for z in zaz if z.get("ukazka")}
    zapisy_osoby = {}   # předek v rodokmenu dvakrát (SAME): zápisy hlavní osoby i všech aliasů
    for k, p in P.items():
        zapisy_osoby.setdefault(SAME.get(k, k), set()).update(p.get("r", []))
    for k, p in P.items():   # čp. z faktů má být v citovaném zápisu
        zapisy = zapisy_osoby.get(SAME.get(k, k), set())
        if p.get("st") != "doc" or not zapisy - ukazka_zaz:   # vymyšlené zápisy ukázky přepis nemají
            continue
        dolozena = set().union(*(cisla_zaz.get(r, set()) | cisla_domu(str(prep.get(r, {}).get("orig", "")))
                                 | cisla_domu(str(prep.get(r, {}).get("cs", ""))) for r in zapisy))
        fakta = [f for f in p.get("f", []) if isinstance(f, str)   # „(podle stromu)“, „(z vyprávění)“ = zdroj označený
                 and not re.search(r"\([^)]*\b(?:strom|vyprávění|rodin)", f, re.I)]
        for c in sorted(set(re.findall(r"čp\.\s*(\d+)", " ".join(fakta))) - dolozena, key=int):
            warn.append(f"osoba {k} ({p.get('n')}): čp. {c} není v žádném citovaném zápisu – ověřit, "
                        "nebo označit zdroj (strom, vyprávění)")

    for name, e in mista.items():
        if "lat" not in e:
            warn.append(f"místo {name}: nemá souřadnice (spusťte tools/mista.py)")
        try:
            re.compile(e.get("re") or "")
        except re.error as ex:
            err.append(f"místo {name}: špatný výraz '{e.get('re')}': {ex}")

    cfg = jload("web.json", {})
    # Chybějící přihlašovací otázku nehlásit pořád – ohlídá ji až nasazení (export_web.py --nasazeni).
    ukazka = ("Rodokmen Novákových", "(ukázka", "vymyšlená rodina", "kovárnu v Holicích čp. 112")
    if any(u in json.dumps(cfg, ensure_ascii=False) for u in ukazka) and "Novák" not in P.get(1, {}).get("n", ""):
        warn.append("web.json: jsou v něm ještě ukázkové texty (Novákovi) – nastav název, příběh a kontakt")

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import mista as mista_modul
    except ImportError:   # kontrola zkopírovaná samostatně (testy) – bez mista.py tuto kontrolu přeskoč
        mista_modul = None
    try:
        import platnost
    except ImportError:   # kontrola zkopírovaná samostatně (testy) – bez platnost.py tuto kontrolu přeskoč
        platnost = None
    if platnost:   # vlastní položky menu (web.md → menu.navic); export je odmítne
        err += [f"web.json: {c}" for c in platnost.chyby_menu(cfg.get("menu"))]
        if c := platnost.chyba_hostingu(cfg.get("prihlaseni")):
            err.append(f"web.json: {c}")
    pojmy = cfg.get("pojmy") if isinstance(cfg.get("pojmy"), dict) else {}   # jak se říká místu webu (web.md → pojmy)
    vyplnene = [k for k in ("misto", "misto_2") if isinstance(pojmy.get(k), str) and pojmy[k].strip()]
    if len(vyplnene) == 1:
        chybi = "misto_2" if vyplnene == ["misto"] else "misto"
        warn.append(f"web.json: pojmy.{vyplnene[0]} je vyplněné, pojmy.{chybi} ne – web použije „obec“; vyplň oba")
    podle_url = {}
    for k, sv in svazky.items():
        url = str((sv or {}).get("url") or "") if isinstance(sv, dict) else ""
        if platnost and (c := platnost.chyba_odkazu(url)):   # jde na web jako odkaz (export ho odmítne)
            err.append(f"svazek {k}: url: {c}")
        if re.search(r"\d{3,}|[0-9a-f]{8}-", url):   # odkaz na konkrétní knihu, ne úvod portálu
            podle_url.setdefault(url.rstrip("/"), []).append(k)
    for url, ks in podle_url.items():
        if len(ks) > 1:   # snímky z jiné knihy, než byla otevřená, dostanou její odkaz
            warn.append(f"svazky {', '.join(ks)} mají stejný odkaz {url} – je to opravdu jedna kniha?")
    for d in (x for x in (jload("dokumenty.json", []) if platnost else []) if isinstance(x, dict)):   # odkazy v údajích o snímku (reference/data.md)
        for c in platnost.udaje_snimku(d)[1]:
            warn.append(f"dokument {d.get('img')}: {c} – export ho vynechá (oprav na https://…)")
    if platnost:   # skupiny a dvojice galerie (reference/data.md, web.md → galerie.skupiny)
        warn += platnost.chyby_galerie([x for x in jload("dokumenty.json", []) if isinstance(x, dict)],
                                       (cfg.get("galerie") or {}).get("skupiny", []) if isinstance(cfg.get("galerie"), dict) else [])
    if platnost and platnost.bez_brany(cfg.get("prihlaseni")):
        nerozhodnute = [str(d.get("img")) for d in jload("dokumenty.json", [])
                        if isinstance(d, dict) and "verejne" not in d and not d.get("skryt")]
        if nerozhodnute:
            warn.append(f"Web bez přihlášení: {len(nerozhodnute)} fotek bez verejne ({', '.join(nerozhodnute[:5])}"
                        f"{', …' if len(nerozhodnute) > 5 else ''}) – jsou na webu; u každé rozhodni verejne: true, "
                        f"nebo false (reference/data.md)")
    for name, ks in (mista_modul.chybejici(P, jload("mista.json", {})).items() if mista_modul else ()):
        warn.append(f"mapa: místo „{name}“ (osoby {ks}) není v data/mista.json – pusť `python3 -I tools/mista.py nova` "
                    f"(je-li to jméno osoby, ignoruj)")

    # Citlivé věci, které jdou na web: ISSUES („Co hledáme“), poznámky a fakta osob, boční příbuzní, texty.
    citlive = re.compile(r"sebevra|vzal[a]? si život|oběsil|zastřelil[a]? se|utopil[a]? se|alkohol|vězen|kriminál|"
                         r"rozvod|rozvedl|psychiatr|léčebn|duševn|rakovin|nemanželsk|cizoložst|dluh|exekuc|interrupc|potrat|"
                         r"příčina:", re.I)   # „† 1990 Praha, příčina: …“ – zdravotní údaj

    hranice = datetime.date.today().year - 100   # posledních ~100 let; staré matriční údaje (nemanželské dítě v 18. stol.) nevadí

    def recent(text):   # datum v závorce („Dovětek (3. 11. 2026)“) je datum zápisu poznámky, ne události
        text = re.sub(r"\(\s*\d{1,2}\.\s*\d{1,2}\.\s*\d{4}\s*\)", "", text)
        return any(int(y) >= hranice for y in re.findall(r"\b(19\d\d|20\d\d)\b", text))

    def popreno(text, m):   # „nejsou dluhy“, „bez dluhů“, „nebyl rozveden“ – slovo je popřené
        return re.search(r"(?:^|\s)(?:bez|žádn\w*|nejsou|nebyl\w*|neměl\w*|nemá\w*|není)\s+(?:\w+\s+)?$",
                         text[max(0, m.start() - 30):m.start()], re.I)
    schvaleno = [s for s in (cfg.get("citlive_schvaleno") if isinstance(cfg.get("citlive_schvaleno"), list) else [])
                 if isinstance(s, str) and len(s.strip()) >= 3]

    def schvalene(text, m):   # uživatel to na web pustil: v web.json „citlive_schvaleno“ je úryvek textu s tímto slovem
        for s in schvaleno:
            i = text.find(s)
            while i >= 0:
                if i <= m.start() and m.end() <= i + len(s):
                    return True
                i = text.find(s, i + 1)
        return False
    texty = [("ISSUES", i if isinstance(i, str) else " ".join(map(str, i.values() if isinstance(i, dict) else i)))
             for i in ns.get("ISSUES", []) if isinstance(i, (str, tuple, list, dict))]
    for k, p in P.items():
        text = " ".join(p.get("f", [])) + " " + p.get("note", "")
        roky = [int(y) for y in re.findall(r"\b1[5-9]\d\d|20\d\d\b", p.get("y", "") + " " + text)]
        texty.append((f"osoba {k}", text + (f" {hranice}" if roky and min(roky) >= 1870 or k < 8 else "")))
    texty += [(f"boční příbuzný {s.get('n')}", s.get("n", "") + " " + s.get("t", "")) for s in SIDE]
    for f in ("zajimavosti.md", "pribeh.md", "novinky.md"):
        if os.path.exists(os.path.join(DATA, f)):
            obsah = open(os.path.join(DATA, f), encoding="utf-8-sig").read()
            if f == "novinky.md":   # datum v nadpisu je den nasazení, ne události – jinak by byla „nedávná“ každá novinka
                obsah = re.sub(r"(?m)^## .*$", "##", obsah)
            texty += [(f, odst) for odst in re.split(r"\n\s*\n|\n(?=#)", obsah)]   # odstavce i oddíly „## …“
    for kde, text in texty:
        if not recent(text):
            continue
        m = next((m for m in citlive.finditer(text) if not schvalene(text, m) and not popreno(text, m)), None)
        if m:
            warn.append(f"CITLIVÉ ({kde}): „…{text[max(0, m.start() - 40):m.end() + 40].strip()}…“ – jde na web; "
                        f"zeptej se uživatele, jestli to tam smí být (reference/soukromi.md); když ano, "
                        f"přidej úryvek textu s tím slovem do web.json „citlive_schvaleno“")

    if not os.path.exists(os.path.join(DATA, "pribeh.md")):
        hlavni = min(LINES) if LINES else 8   # bez LINES rod po meči (otec otce otce)
        jmeno = (LINES[hlavni][0] if LINES else
                 (P.get(8) or P.get(1) or {}).get("n", "").split()[-1:] or ["po meči"])
        jmeno = jmeno if isinstance(jmeno, str) else jmeno[0]
        n = max((k.bit_length() for k in P if isinstance(k, int) and k >= 8 and k >> (k.bit_length() - 4) == hlavni),
                default=0)
        if n >= 6:
            warn.append(f"rod {jmeno} má už {n} generací – je čas napsat příběh rodu "
                        f"(data/pribeh.md, reference/pribehy.md); koncept nejdřív ukaž uživateli v chatu")

    for kde, text in texty_webu(P, SIDE, domy.get("D", {})):
        if stopy := pracovni_stopy(text):
            warn.append(f"{kde}: pracovní poznámka na webu ({', '.join(stopy[:3])}) – čtenáři nepomůže; přepiš ji, nebo dej "
                        f"do <!-- … --> (v osoby.py a domy.py do komentáře #), reference/data.md")

    for rel, jmeno in chybejici_nastroje():
        warn.append(f"{rel} zmiňuje {jmeno}, ale v tools/, data/ ani pracovni/ není (přejmenovaný nebo odstraněný nástroj? "
                    "oprav text, přeškrtni ho, nebo jméno zapiš do data/web.json „nastroje_historie“)")

    log = os.path.join(DATA, "research_log.md")
    rows = sum(1 for l in open(log, encoding="utf-8-sig") if re.match(r"^\| \d+ \|", l)) if os.path.exists(log) else 0
    print((f"{len(domy.get('D', {}))} domů, " if domy else "") + f"{len(P)} osob, {len(zaz)} zápisů, {len(svazky)} svazků, {rows} řádků deníku")
    for e in err:
        print("CHYBA:", e)
    for w in warn:
        print("upozornění:", w)
    for i in info:
        print("informace:", i)
    if not err and not warn:
        print("Vše v pořádku.")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
