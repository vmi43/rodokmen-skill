#!/usr/bin/env python3
"""Přidá nebo nahradí jednu položku v datech projektu – formát souboru zůstane stejný (odsazení 1, české znaky, konce
řádků LF), takže změna v historii je jen ta jedna položka.

Použití (z kořene projektu):
  zapis.py <soubor> <klíč> <vstup.json> [--sloucit | --prepsat]
    soubor     zaznamy | svazky | prepisy | zvyrazneni | mista | dokumenty | mapy | web   (= data/<soubor>.json)
    klíč       zaznamy: „klic“ zápisu; dokumenty, mapy: „img“; web: pole nastavení (uvod, pribeh, prihlaseni,
               zajimavosti_na_uvodu, nazev…); ostatní: klíč ve slovníku (id svazku, klíč zápisu, obec)
    vstup.json soubor s jedním objektem JSON (napiš ho nástrojem Write do pracovni/_vstupy/; odtud ho zapis.py po
               úspěšném zápisu smaže, jinde nic nemaže), „-“ = ze vstupu
    --sloucit  jen změní / doplní uvedená pole, ostatní pole položky nechá
    --prepsat  nahradí položku celou, i když nový vstup některá dosavadní pole nemá (ta se ztratí)
Položka se stejným klíčem se nahradí, jinak se přidá na konec. Chyběla-li by v náhradě pole, která položka měla,
nástroj nic nezmění a vypíše je (pak --sloucit, nebo --prepsat). Python skripty ani `sed -i` na data nepoužívej.
  zapis.py denik "<zdroj>" "<rozsah>" "<hledáno>" "<výsledek>" "<citace>" [--datum "10. 11. 2026"]
    přidá řádek do deníku data/research_log.md; číslo # přidělí sám (nejvyšší + 1) až pod zámkem těsně před
    zápisem – dvě session na jedné zakázce si čísla nepřepíšou. Datum výchozí dnes. Řádky deníku piš jen takhle.
  zapis.py odkaz <osoba> <klíč zápisu> [<klíč> …]
    Přidá klíč(e) do seznamu `r` v data/osoby.py: osoba = Kekulého číslo (P), nebo část jména bočního příbuzného
    (SIDE, musí sedět na jediného). Zbytek souboru zůstane doslova, klíč musí být v zaznamy.json.
  zapis.py ged <číslo osoby> <@I…@> [<uid>]
    Vazba osoby na původní strom (GEDCOM z MyHeritage…): nastaví v data/osoby.py pole ged (a uid = _UID).
    Hromadně pro celý strom: ged_import.py <strom.ged> "Výchozí osoba" --ged-id --zapsat.
  zapis.py --smazat <klíč zápisu>
    Smaže zápis, který se ukázal jako omyl (cizí rodina): položku v zaznamy, prepisy a zvyrazneni (zbytek souborů
    zůstane doslova) a výřezy vyrezy/<klíč>.jpg a zdroje/<klíč>.jpg přesune do pracovni/smazano_<datum>/ (jdou vrátit).
    Když zápis ještě cituje osoba, boční příbuzný nebo text na webu (osoby.py, pribeh.md, zajimavosti.md, novinky.md, web.json),
    nic nesmaže a vypíše kde; zmínky v deníku a dalších poznámkách jen ohlásí.
Souběžní pomocníci se střídají přes zámek (pracovni/.zamky/), žádný zápis se neztratí. Ostatní nástroje u nás zapisují do data/ po svém (ne přes zapis()).

Původ: převzato z vzoha/dejiny-domu-skill (skills/dejiny-domu/tools/zapis.py), commit 32bef07; úpravy: věta o ostatních nástrojích, mazání vstupu z pracovni/_vstupy/.
Podpříkaz `odkaz` (a čtení vstupu v UTF-8): převzato z sarsonj/rodokmen-skill (skills/rodokmen/tools/zapis.py), commit 0fb0c03.
Ochrana před tichým přepsáním (--prepsat): podle sarsonj/rodokmen-skill, commit 7feb9d9.
Podpříkaz `ged` (nastav()): převzato z sarsonj/rodokmen-skill, commit 57b6964.
Podpříkaz `--smazat` (smazat()): převzato z sarsonj/rodokmen-skill PR #89 (upstream #54), commit efdb929; úpravy:
zápis pod zámkem a atomicky, kontrola citací pod zámky všech tří souborů.
"""
import ast, contextlib, json, os, re, shutil, sys, tempfile, time
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdin, "reconfigure"):   # vstup „-“ (roura, heredoc) je UTF-8; na Windows by se jinak četl v cp1250
    sys.stdin.reconfigure(encoding="utf-8-sig")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(ROOT, "data", "STAV.md")):   # spuštěno ze složky skillu: data projektu tam nejsou, zápis by šel do skillu
    sys.exit(f"{os.path.basename(__file__)}: {ROOT} není složka projektu (chybí data/STAV.md). "
             f"Spusť projektovou kopii z kořene projektu: python3 -I tools/{os.path.basename(__file__)} …")
SEZNAMY = {"zaznamy": "klic", "dokumenty": "img", "mapy": "img"}   # soubory se seznamem: pole, podle kterého se položka pozná
SLOVNIKY = {"svazky", "prepisy", "zvyrazneni", "mista", "web"}
LIBOVOLNE = {"web"}   # hodnota nemusí být objekt (web.json: „nazev“ je text, „zajimavosti_na_uvodu“ seznam)
WS = re.compile(r"\s*")
VSTUPY = os.path.join(ROOT, "pracovni", "_vstupy")   # vstupy odsud zapis.py po úspěšném zápisu smaže
CEKANI_NA_ZAMEK = 60   # s; zámek drží jen pár milisekund, déle = zaseknutý proces


def polozky(text):
    """Položky nejvyšší úrovně: [(klíč nebo None, začátek hodnoty, konec hodnoty)] – pozice v původním textu."""
    dec, i = json.JSONDecoder(), WS.match(text).end()
    otevreni, i, out = text[i], i + 1, []
    while True:
        i = WS.match(text, i).end()
        if text[i] in "]}":
            return out
        klic = None
        if otevreni == "{":
            klic, i = dec.raw_decode(text, i)
            i = WS.match(text, WS.match(text, i).end() + 1).end()   # za dvojtečku
        _, j = dec.raw_decode(text, i)
        out.append((klic, i, j))
        i = WS.match(text, j).end()
        if text[i] == ",":
            i += 1


def jako(text, s, e, v):
    """Hodnota v JSON ve stejném stylu jako text[s:e] (na jednom řádku, nebo odsazená stejným krokem; bez vzoru po jedné mezeře)."""
    if "\n" not in text[s:e]:
        return json.dumps(v, ensure_ascii=False)
    odsazeni = text[text.rfind("\n", 0, s) + 1:s]
    odsazeni = odsazeni[:len(odsazeni) - len(odsazeni.lstrip())]
    dalsi = text[text.index("\n", s) + 1:]   # první řádek uvnitř hodnoty: krok odsazení, jaký soubor už má
    dalsi = dalsi[:len(dalsi) - len(dalsi.lstrip())]
    krok = dalsi[len(odsazeni):] if dalsi.startswith(odsazeni) and "\n" not in dalsi else ""
    return json.dumps(v, ensure_ascii=False, indent=krok or 1).replace("\n", "\n" + odsazeni)


@contextlib.contextmanager
def zamek(nazev):
    """Výhradní přístup k data/<nazev>.json napříč procesy; systém zámek uvolní i po pádu procesu."""
    slozka = os.path.join(ROOT, "pracovni", ".zamky")
    os.makedirs(slozka, exist_ok=True)
    with open(os.path.join(slozka, nazev + ".lock"), "a+b") as f:
        if os.name == "nt":
            import msvcrt
            zamkni = lambda: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            odemkni = lambda: msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            zamkni = lambda: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            odemkni = lambda: fcntl.flock(f, fcntl.LOCK_UN)
        f.seek(0)   # msvcrt zamyká bajty od aktuální pozice – zamknout i odemknout musí stejný bajt
        konec = time.time() + CEKANI_NA_ZAMEK
        while True:
            try:
                zamkni()
                break
            except OSError:
                if time.time() > konec:
                    sys.exit(f"data/{nazev}.json zapisuje jiný proces déle než {CEKANI_NA_ZAMEK} s – "
                             "zkontroluj, jestli nějaký nevisí, a zkus to znovu.")
                time.sleep(0.05)
        try:
            yield
        finally:
            f.seek(0)
            odemkni()


def zapis(nazev, klic, obj, sloucit=False, prepsat=False):
    """Přidá nebo nahradí položku `klic` v data/<nazev>.json; vrací True, když ji přidal."""
    if not isinstance(obj, dict) and nazev not in LIBOVOLNE:
        sys.exit("Vstup musí být jeden objekt JSON ({…}).")
    if nazev in LIBOVOLNE and isinstance(obj, dict) and set(obj) == {klic}:
        sys.exit(f"Vstup je {{\"{klic}\": …}}, ale má to být přímo hodnota pole „{klic}“ (bez obalu) – nic jsem nezapsal.")
    if sloucit and not isinstance(obj, dict):
        sys.exit("--sloucit jde jen s objektem JSON ({…}).")
    try:   # osamělá polovina páru UTF-16 (\ud800 ve vstupu) by spadla až při zápisu – odmítnout dřív, než se sáhne na data
        json.dumps([klic, obj], ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError as e:
        sys.exit(f"Vstup obsahuje neplatný znak ({e.object[e.start:e.end]!r}, poškozená diakritika?) – oprav ho, nic jsem nezapsal.")
    seznam = nazev in SEZNAMY
    if seznam and obj.setdefault(SEZNAMY[nazev], klic) != klic:
        sys.exit(f"Klíč „{klic}“ nesedí s „{SEZNAMY[nazev]}“ ve vstupu („{obj[SEZNAMY[nazev]]}“).")
    path = os.path.join(ROOT, "data", nazev + ".json")
    with zamek(nazev):   # čtení i zápis pod jedním zámkem, jinak by souběžný zápis přepsal cizí změnu
        text = open(path, encoding="utf-8-sig").read() if os.path.exists(path) else ""
        try:
            data = json.loads(text) if text.strip() else ([] if seznam else {})
            if not isinstance(data, list if seznam else dict):
                raise ValueError("čekal jsem " + ("seznam [ … ]" if seznam else "slovník { … }"))
        except ValueError as e:
            sys.exit(f"data/{nazev}.json nejde přečíst ({e}) – oprav ho nejdřív (git diff ukáže poslední změnu).")

        poz = polozky(text) if data else []
        if seznam:
            idx = next((n for n, x in enumerate(data) if isinstance(x, dict) and x.get(SEZNAMY[nazev]) == klic), None)
        else:
            idx = next((n for n, (k, _, _) in enumerate(poz) if k == klic), None)
        stare = None if idx is None else (data[idx] if seznam else data[klic])
        if sloucit and stare is not None and not isinstance(stare, dict):
            sys.exit(f"data/{nazev}.json: „{klic}“ není objekt, --sloucit ho neumí doplnit – zapiš celou novou hodnotu bez --sloucit.")
        nove = {**stare, **obj} if sloucit and isinstance(stare, dict) else obj
        ztracena = sorted(set(stare) - set(nove)) if isinstance(stare, dict) and isinstance(nove, dict) and not prepsat else []
        if ztracena:   # tiché přepsání by smazalo pole (např. podrobný seznam obcí svazku)
            sys.exit(f"data/{nazev}.json: „{klic}“ už existuje a náhrada nemá pole {', '.join(ztracena)} – nic jsem "
                     "nezměnil. Doplnit / změnit jen uvedená pole: --sloucit; nahradit celé (pole se ztratí): --prepsat.")
        if not poz:   # prázdný nebo nový soubor
            text = json.dumps([nove] if seznam else {klic: nove}, ensure_ascii=False, indent=1) + "\n"
        elif idx is not None:   # nahradit jen text té jedné položky, zbytek souboru zůstane doslova
            _, s, e = poz[idx]
            text = text[:s] + jako(text, s, e, nove) + text[e:]
        else:   # přidat za poslední položku ve stejném stylu
            _, s, e = poz[-1]
            radek = text[text.rfind("\n", 0, s) + 1:s]
            odsazeni = radek[:len(radek) - len(radek.lstrip())]
            text = (text[:e] + ",\n" + odsazeni + ("" if seznam else json.dumps(klic, ensure_ascii=False) + ": ")
                    + jako(text, s, e, nove) + text[e:])
        json.loads(text)   # pojistka: výsledek musí být platný JSON

        zapis_atomicky(path, text)
        return idx is None


def zapis_atomicky(path, text):
    """Celý soubor naráz přes dočasný soubor – při chybě nezůstane rozepsaný."""
    fd, tmp = tempfile.mkstemp(prefix=".zapis_", suffix=".tmp", dir=os.path.dirname(path))
    try:
        with open(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def bez_polozky(text, poz, idx):
    """Text JSON bez položky idx – zbytek souboru zůstane doslova (stejně jako při nahrazení)."""
    if len(poz) == 1:
        zacatek = WS.match(text).end()
        return text[:zacatek + 1] + text[text.rindex("]" if text[zacatek] == "[" else "}"):]
    if idx > 0:   # od konce předchozí hodnoty: „,\n <klíč>: hodnota“
        return text[:poz[idx - 1][2]] + text[poz[idx][2]:]
    zacatek = WS.match(text, WS.match(text).end() + 1).end()      # první položka (u slovníku i s klíčem)
    za = WS.match(text, poz[0][2]).end() + 1                      # za čárku
    return text[:zacatek] + text[WS.match(text, za).end():]


BLOKUJE = ("osoby.py", "pribeh.md", "zajimavosti.md", "novinky.md", "web.json")   # z nich vzniká obsah webu – citace musí pryč


def kdo_cituje(klic):
    """Soubory v data/ (osoby.py, markdown, web.json), ve kterých je klíč zápisu ještě použitý."""
    data = os.path.join(ROOT, "data")
    vzor = re.compile(r"(?<![\w-])" + re.escape(klic) + r"(?![\w-])")
    return [f for f in sorted(os.listdir(data)) if f.endswith((".py", ".md")) or f == "web.json"
            if vzor.search(open(os.path.join(data, f), encoding="utf-8-sig").read())]


def smazat(klic):
    """Smaže zápis z zaznamy, prepisy a zvyrazneni; výřezy přesune do pracovni/smazano_<datum>/."""
    zminky = kdo_cituje(klic)
    cituje = [f for f in zminky if f in BLOKUJE]
    if cituje:
        sys.exit(f"Zápis „{klic}“ nesmazán: ještě ho cituje {', '.join('data/' + f for f in cituje)}. "
                 "Nejdřív ho odeber z „r“ osob a z textů, pak smaž znovu.")
    smazano = []
    with contextlib.ExitStack() as zamky:   # všechny tři soubory naráz – souběžný zápis nevrátí půlku zápisu
        for nazev in ("zaznamy", "prepisy", "zvyrazneni"):
            zamky.enter_context(zamek(nazev))
        for nazev in ("zaznamy", "prepisy", "zvyrazneni"):
            path = os.path.join(ROOT, "data", nazev + ".json")
            if not os.path.exists(path):
                continue
            text = open(path, encoding="utf-8-sig").read()
            try:
                data = json.loads(text) if text.strip() else None
            except ValueError as e:
                sys.exit(f"data/{nazev}.json nejde přečíst ({e}) – oprav ho nejdřív (git diff ukáže poslední změnu)."
                         + (f" Už smazáno: {', '.join(smazano)}." if smazano else ""))
            if not data:
                continue
            poz = polozky(text)
            if nazev in SEZNAMY:
                idx = next((n for n, x in enumerate(data) if isinstance(x, dict) and x.get(SEZNAMY[nazev]) == klic), None)
            else:
                idx = next((n for n, (k, _, _) in enumerate(poz) if k == klic), None)
            if idx is None:
                continue
            novy = bez_polozky(text, poz, idx)
            ocekavano = [x for n, x in enumerate(data) if n != idx] if nazev in SEZNAMY else \
                {k: v for k, v in data.items() if k != klic}
            if json.loads(novy) != ocekavano:   # pojistka: smazala se právě ta jedna položka
                sys.exit(f"data/{nazev}.json: smazání by změnilo víc než jednu položku – tenhle soubor jsem nezměnil."
                         + (f" Už smazáno: {', '.join(smazano)}." if smazano else ""))
            zapis_atomicky(path, novy)
            smazano.append(f"data/{nazev}.json")
    kam = os.path.join(ROOT, "pracovni", "smazano_" + time.strftime("%Y%m%d"))
    for slozka in ("vyrezy", "zdroje"):
        obr = os.path.join(ROOT, slozka, klic + ".jpg")
        if os.path.exists(obr):
            cil = os.path.join(kam, slozka, klic + ".jpg")
            if os.path.exists(cil):   # stejný klíč smazaný dnes podruhé – starší výřez nepřepsat
                cil = os.path.join(kam, slozka, f"{klic}_{time.strftime('%H%M%S')}.jpg")
            os.makedirs(os.path.dirname(cil), exist_ok=True)
            shutil.move(obr, cil)
            smazano.append(f"{slozka}/{klic}.jpg → {os.path.relpath(cil, ROOT)}")
    if not smazano:
        sys.exit(f"Zápis „{klic}“ v datech není.")
    print(f"smazán zápis „{klic}“: " + "; ".join(smazano))
    jinde = [f for f in zminky if f not in BLOKUJE]
    if jinde:
        print(f"Zmiňuje ho i {', '.join('data/' + f for f in jinde)} – text nech, odkaz na web („/zdroj/{klic}/“) "
              "případně uprav (npm run data ho ohlásí jako nefunkční).")
    print("Do deníku (zapis.py denik) zapiš, proč zápis nepatří k rodině – ať ho příště nikdo nenajde „znovu“.")


RADEK_DENIKU = re.compile(r"^\|\s*(\d+)\s*\|", re.M)


def bunka(text):
    """Text do buňky tabulky Markdownu: bez nových řádků, svislítko escapované."""
    return re.sub(r"\s+", " ", str(text)).strip().replace("|", "\\|")


def dnes():
    t = time.localtime()
    return f"{t.tm_mday}. {t.tm_mon}. {t.tm_year}"


def zapis_denik(zdroj, rozsah, hledano, vysledek, citace, datum=None):
    """Přidá řádek do data/research_log.md za poslední řádek tabulky; vrací přidělené číslo."""
    path = os.path.join(ROOT, "data", "research_log.md")
    with zamek("research_log"):   # číslo i zápis pod jedním zámkem – souběžná session dostane další číslo
        try:
            text = open(path, encoding="utf-8-sig").read()
        except OSError:
            sys.exit("data/research_log.md chybí – založ projekt přes novy_projekt.py.")
        hlavicka = re.search(r"^\|\s*#\s*\|.*\n\|[-| :]+\|[ \t]*$", text, re.M)
        if not hlavicka:
            sys.exit("V data/research_log.md chybí tabulka „| # | datum | zdroj | rozsah | hledáno | výsledek | citace |“.")
        cislo = max((int(c) for c in RADEK_DENIKU.findall(text)), default=0) + 1
        radky = text[hlavicka.end():].split("\n")
        konec = hlavicka.end()   # za poslední řádek tabulky (tabulka končí prvním řádkem bez „|“)
        for r in radky[1:]:
            if not r.startswith("|"):
                break
            konec += len(r) + 1
        radek = "| " + " | ".join([str(cislo), bunka(datum or dnes())] + [bunka(x) for x in
                                  (zdroj, rozsah, hledano, vysledek, citace)]) + " |"
        text = text[:konec] + "\n" + radek + text[konec:] if konec < len(text) else text.rstrip("\n") + "\n" + radek + "\n"
        zapis_atomicky(path, text)
    return cislo


def bajty_pozice(src):
    """(řádek, sloupec v bajtech UTF-8) z ast → pozice v bajtech celého souboru."""
    starts, n = [0], 0
    for radek in src.split(b"\n"):
        n += len(radek) + 1
        starts.append(n)
    return lambda line, col: starts[line - 1] + col


def nacti_osoby(src):
    ns = {}
    exec(compile(src, "data/osoby.py", "exec"), ns)
    return ns


def odkaz(osoba, klice):
    path = os.path.join(ROOT, "data", "osoby.py")
    src = open(path, "rb").read()
    try:
        strom = ast.parse(src)
        pred = nacti_osoby(src)
    except Exception as e:
        sys.exit(f"data/osoby.py nejde načíst ({e}) – oprav ho nejdřív (git diff ukáže poslední změnu).")
    try:
        zaznamy = {z.get("klic") for z in json.load(open(os.path.join(ROOT, "data", "zaznamy.json"), encoding="utf-8-sig"))}
    except (OSError, ValueError) as e:
        sys.exit(f"data/zaznamy.json nejde přečíst ({e}).")
    chybi = [k for k in klice if k not in zaznamy]
    if chybi:
        sys.exit(f"Zápis {', '.join(chybi)} v data/zaznamy.json není – nejdřív ho zapiš (zapis.py zaznamy …).")

    def hodnota(jmeno):   # P = {…} / SIDE = […] na nejvyšší úrovni
        for uzel in strom.body:
            if isinstance(uzel, ast.Assign) and any(isinstance(t, ast.Name) and t.id == jmeno for t in uzel.targets):
                return uzel.value
        return None

    if re.fullmatch(r"\d+", osoba):
        P, k = hodnota("P"), int(osoba)
        volani = None
        if isinstance(P, ast.Dict):
            volani = next((v for kl, v in zip(P.keys, P.values) if isinstance(kl, ast.Constant) and kl.value == k), None)
        if volani is None:
            sys.exit(f"Osoba {k} v P (data/osoby.py) není.")
        popis, stare = f"osoba {k} ({pred['P'][k].get('n')})", pred["P"][k]
    else:
        side = hodnota("SIDE")
        kandidati = []
        for i, v in enumerate(side.elts if isinstance(side, ast.List) else []):
            n = next((kw.value.value for kw in getattr(v, "keywords", []) if kw.arg == "n" and isinstance(kw.value, ast.Constant)), "")
            if osoba.lower() in str(n).lower():
                kandidati.append((i, v, n))
        if len(kandidati) != 1:
            sys.exit(f"Bočního příbuzného „{osoba}“ " + ("v SIDE není." if not kandidati else
                     "je víc: " + "; ".join(n for _, _, n in kandidati) + " – napiš delší část jména."))
        i, volani, n = kandidati[0]
        popis, stare = f"boční příbuzný {n}", pred["SIDE"][i]
    jako_dict = isinstance(volani, ast.Call) and getattr(volani.func, "id", "") == "dict" and not volani.args
    if not (jako_dict or isinstance(volani, ast.Dict)):
        sys.exit(f"{popis}: čekal jsem dict(…) nebo {{…}} – uprav ručně.")

    nove = [k for k in klice if k not in (stare.get("r") or [])]
    if not nove:
        print(f"{popis}: zápis už má, nic neměním.")
        return
    pos = bajty_pozice(src)
    if jako_dict:
        r = next((kw.value for kw in volani.keywords if kw.arg == "r"), None)
    else:
        r = next((v for kl, v in zip(volani.keys, volani.values) if isinstance(kl, ast.Constant) and kl.value == "r"), None)
    # styl uvozovek podle souboru: první řetězec v položce (v ukázce a z importu bývají apostrofy)
    prvni = next((n for n in ast.walk(volani) if isinstance(n, ast.Constant) and isinstance(n.value, str)), None)
    apostrof = prvni is not None and src[pos(prvni.lineno, prvni.col_offset):][:1] == b"'"
    retez = lambda k: (repr(k) if apostrof else json.dumps(k, ensure_ascii=False))
    vlozit = ", ".join(retez(k) for k in nove).encode("utf-8")
    if r is not None:
        if not isinstance(r, ast.List):
            sys.exit(f"{popis}: r není seznam [ … ] – uprav ručně.")
        konec = pos(r.end_lineno, r.end_col_offset) - 1          # pozice „]“
        pred_z = src[:konec].rstrip()
        oddel = b"" if not r.elts else (b" " if pred_z.endswith(b",") else b", ")
    else:
        konec = pos(volani.end_lineno, volani.end_col_offset) - 1   # pozice „)“ nebo „}“
        pred_z = src[:konec].rstrip()
        klic_r = b"r=[" if jako_dict else (retez("r") + ": [").encode()
        oddel = (b" " if pred_z.endswith(b",") else b", ") + klic_r
        vlozit += b"]"
    if r is not None and not r.elts:   # r=[] → r=["klíč"]
        novy = src[:konec] + vlozit + src[konec:]
    else:   # za poslední prvek / argument; mezery a konec řádku před „]“ či „)“ zůstanou
        novy = pred_z + oddel + vlozit + src[len(pred_z):]

    # pojistka: soubor jde načíst, u osoby přibyly jen ty klíče a nic jiného se nezměnilo
    try:
        po = nacti_osoby(novy)
    except Exception as e:
        sys.exit(f"Úprava by rozbila data/osoby.py ({e}) – nic jsem nezapsal, uprav ručně.")
    ocekavane = dict(pred)
    if popis.startswith("osoba"):
        ocekavane["P"] = {**pred["P"], k: {**stare, "r": (stare.get("r") or []) + nove}}
    else:
        ocekavane["SIDE"] = [*pred["SIDE"][:i], {**stare, "r": (stare.get("r") or []) + nove}, *pred["SIDE"][i + 1:]]
    for jmeno in ("P", "SIDE", "LINES", "ISSUES", "HYPOTEZY", "SAME"):
        if po.get(jmeno) != ocekavane.get(jmeno):
            sys.exit(f"Úprava by změnila i {jmeno} – nic jsem nezapsal, uprav ručně.")

    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(novy)
    os.replace(tmp, path)
    print(f"data/osoby.py: {popis} – přidán zápis {', '.join(nove)}")


def nastav(k, pole):
    """Nastaví u osoby k v P (data/osoby.py) textová pole (např. ged, uid): existující hodnotu nahradí, chybějící
    pole přidá na konec dict(…). Zbytek souboru zůstane doslova; pojistka jako u odkaz()."""
    path = os.path.join(ROOT, "data", "osoby.py")
    src = open(path, "rb").read()
    try:
        pred = nacti_osoby(src)
    except Exception as e:
        sys.exit(f"data/osoby.py nejde načíst ({e}) – oprav ho nejdřív (git diff ukáže poslední změnu).")
    if k not in pred.get("P", {}):
        sys.exit(f"Osoba {k} v P (data/osoby.py) není.")
    stare = pred["P"][k]
    zmeny = {kl: v for kl, v in pole.items() if stare.get(kl) != v}
    if not zmeny:
        print(f"data/osoby.py: osoba {k} ({stare.get('n')}) – už má {', '.join(f'{a}={b}' for a, b in pole.items())}")
        return
    novy = src
    for kl, v in zmeny.items():
        strom = ast.parse(novy)
        P = next((u.value for u in strom.body if isinstance(u, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == "P" for t in u.targets)), None)
        volani = next((v2 for kk, v2 in zip(P.keys, P.values) if isinstance(kk, ast.Constant) and kk.value == k), None) \
            if isinstance(P, ast.Dict) else None
        jako_dict = isinstance(volani, ast.Call) and getattr(volani.func, "id", "") == "dict" and not volani.args
        if not (jako_dict or isinstance(volani, ast.Dict)):
            sys.exit(f"osoba {k}: čekal jsem dict(…) nebo {{…}} – uprav ručně.")
        pos = bajty_pozice(novy)
        prvni = next((n for n in ast.walk(volani) if isinstance(n, ast.Constant) and isinstance(n.value, str)), None)
        apostrof = prvni is not None and novy[pos(prvni.lineno, prvni.col_offset):][:1] == b"'"
        retez = lambda s: (repr(s) if apostrof else json.dumps(s, ensure_ascii=False)).encode("utf-8")
        if jako_dict:
            uzel = next((kw.value for kw in volani.keywords if kw.arg == kl), None)
        else:
            uzel = next((v2 for kk, v2 in zip(volani.keys, volani.values)
                         if isinstance(kk, ast.Constant) and kk.value == kl), None)
        if uzel is not None:   # nahradit hodnotu
            a, b = pos(uzel.lineno, uzel.col_offset), pos(uzel.end_lineno, uzel.end_col_offset)
            novy = novy[:a] + retez(v) + novy[b:]
        else:                  # přidat za poslední argument / položku
            konec = pos(volani.end_lineno, volani.end_col_offset) - 1   # „)“ nebo „}“
            pred_z = novy[:konec].rstrip()
            oddel = b" " if pred_z.endswith(b",") else b", "
            klic = (kl + "=").encode() if jako_dict else retez(kl) + b": "
            novy = pred_z + oddel + klic + retez(v) + novy[len(pred_z):]
    try:
        po = nacti_osoby(novy)
    except Exception as e:
        sys.exit(f"Úprava by rozbila data/osoby.py ({e}) – nic jsem nezapsal, uprav ručně.")
    ocekavane = dict(pred)
    ocekavane["P"] = {**pred["P"], k: {**stare, **zmeny}}
    for jmeno in ("P", "SIDE", "LINES", "ISSUES", "HYPOTEZY", "SAME"):
        if po.get(jmeno) != ocekavane.get(jmeno):
            sys.exit(f"Úprava by změnila i {jmeno} – nic jsem nezapsal, uprav ručně.")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(novy)
    os.replace(tmp, path)
    print(f"data/osoby.py: osoba {k} ({stare.get('n')}) – " + ", ".join(f"{a}={b}" for a, b in zmeny.items()))


def main():
    if sys.argv[1:2] == ["--smazat"]:
        if len(sys.argv) != 3:
            sys.exit("Použití: zapis.py --smazat <klíč zápisu>")
        return smazat(sys.argv[2])
    if sys.argv[1:2] == ["ged"]:
        if len(sys.argv) not in (4, 5) or not re.fullmatch(r"\d+", sys.argv[2]) \
                or not re.fullmatch(r"@[^@\s]+@", sys.argv[3]):
            sys.exit("Použití: zapis.py ged <číslo osoby> <@I…@> [<uid>]  (ID osoby z původního GEDCOM, např. @I500001@)")
        return nastav(int(sys.argv[2]), {"ged": sys.argv[3], **({"uid": sys.argv[4]} if len(sys.argv) == 5 else {})})
    if sys.argv[1:2] == ["odkaz"]:
        if len(sys.argv) < 4:
            sys.exit(__doc__)
        return odkaz(sys.argv[2], sys.argv[3:])
    if sys.argv[1:2] == ["denik"]:
        a = sys.argv[2:]
        datum = None
        if "--datum" in a:
            i = a.index("--datum")
            datum = a[i + 1] if i + 1 < len(a) else sys.exit("--datum: chybí hodnota")
            del a[i:i + 2]
        if len(a) != 5:
            sys.exit('Použití: zapis.py denik "<zdroj>" "<rozsah>" "<hledáno>" "<výsledek>" "<citace>" [--datum "10. 11. 2026"]')
        print(f"data/research_log.md: přidán řádek {zapis_denik(*a, datum=datum)}")
        return
    args = [a for a in sys.argv[1:] if a not in ("--sloucit", "--prepsat")]
    sloucit, prepsat = "--sloucit" in sys.argv, "--prepsat" in sys.argv
    if sloucit and prepsat:
        sys.exit("--sloucit a --prepsat nejdou spolu – vyber jedno.")
    if len(args) != 3 or args[0] not in {*SEZNAMY, *SLOVNIKY}:
        sys.exit(__doc__)
    nazev, klic, vstup = args
    try:
        if vstup == "-":
            obj = json.load(sys.stdin)
        else:
            with open(vstup, encoding="utf-8-sig") as f:   # zavřít před smazáním (Windows otevřený soubor nesmaže)
                obj = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"Vstup {vstup} není platný JSON: {e}")
    if nazev == "prepisy" and (not isinstance(obj, dict) or set(obj) - {"orig", "cs"}):
        sys.exit("prepisy: povolené klíče jsou jen 'orig' (přepis) a 'cs' (překlad), viz reference/data.md")
    pridano = zapis(nazev, klic, obj, sloucit=sloucit, prepsat=prepsat)
    print(f"data/{nazev}.json: {'přidáno' if pridano else 'změněno'} „{klic}“")
    if vstup != "-" and os.path.dirname(os.path.realpath(vstup)) == os.path.realpath(VSTUPY):
        os.remove(vstup)   # obsah je v data/ (a v gitu); vstupy jinde nemažeme


if __name__ == "__main__":
    main()
