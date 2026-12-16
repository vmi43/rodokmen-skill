#!/usr/bin/env python3
"""Hledání svazků na portálu ARON (SOA Zámrsk, fond Sbírka matrik Východočeského kraje).
Použití: aron_search.py "<text v popisu, např. obec>" [filtr názvu fondu] [max] [--sken]
  --sken: u každého svazku (nejvýš 40, po jednom dotazu přes brzdu) doplní počet snímků, nebo „BEZ SNÍMKŮ“
  Víc slov oddělených čárkou musí být v popisu všechna: "Vinice,Hořice" = Vinice ve farnosti Hořice
  (stejnojmenných obcí bývá víc – výsledky jsou proto seřazené podle farnosti / první obce v popisu).
Vypíše: apu_id | signatura, druh a roky | popis (obce, které svazek pokrývá).
Vypisuje i svazky bez snímků (hlavně 20. století, ale i oddací kniha z roku 1939 může být jen v badatelně: lhůta 75 let
ještě neznamená online) – jestli je svazek online, ukáže --sken nebo `aron_img.py <apu_id> info` (scans: 0 = není).

aron_search.py scitani "<obec>"
  Sčítací operáty obce (1857–1921) ze všech okresních archivů. Jsou ve fondech „Okresní úřad …“ (strom Sčítací
  operáty › rok › soudní okres › obec) a obec má v popisu jen svůj název – hledání slovem „sčítání“ je nenajde.
  Osada bývá pod tehdejší obcí (Švihov pod Krupínem): když nic, zkus obec, ke které osada patřila.
  Vypíše: apu_id | rok | archiv, fond, cesta | popis | snímků (0 = jen v badatelně).
  Původ: vzoha/dejiny-domu-skill eb7e19c (MIT), upraveno."""
import http.client, json, re, sys, time, urllib.request
if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help")):   # nápověda místo pádu
    sys.exit(__doc__.strip())
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda proti zablokování archivem (společný limit dotazů, tools/slusne.py)
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

API = "https://aron.vychodoceskearchivy.cz/api/aron"

def post(path, body, tries=3):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    for attempt in range(tries):   # ARON občas neodpoví (timeout) – zkusit znovu s pauzou
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except (OSError, http.client.HTTPException):   # i přerušená odpověď (IncompleteRead)
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))

def search(desc, name="Sbírka matrik Východočeského kraje", maxn=500):
    out, offset = [], 0
    while True:
        d = post("/apu/listview?listType=SEARCH", {
            "filters": [{"field": "type", "operation": "EQ", "value": "ARCH_DESC"},
                        *([{"operation": "FTXF", "field": "name", "value": name}] if name else []),
                        *({"operation": "FTXF", "field": "description", "value": w.strip()}
                          for w in desc.split(",") if w.strip())],
            "sort": [], "offset": offset, "size": 100, "aggregations": []})
        items = d.get("items", [])
        out += items
        offset += len(items)
        if not items or offset >= min(d.get("count", 0), maxn):
            return out, d.get("count")

def place(desc):
    """Řadicí klíč: popis bez úvodního druhu knihy („římskokatolická matrika NAROZENÝCH, …“), tj. od farnosti / první obce."""
    parts = (desc or "").split(", ")
    while parts and re.search(r"matrika|index", parts[0]):
        parts.pop(0)
    return re.sub(r"^\(?(farnost|soudní okres) ", "", ", ".join(parts))

def detail(apu_id, tries=3):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(f"{API}/apu/{apu_id}", timeout=90) as r:
                return json.load(r)
        except (OSError, http.client.HTTPException):   # i přerušená odpověď (IncompleteRead)
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))

def predkove(d):
    """Popisy nadřazených úrovní od nejbližší (soudní okres, rok sčítání, Sčítací operáty, …)."""
    out, p = [], d.get("parent")
    while isinstance(p, dict):
        out.append(p.get("description") or "")
        p = p.get("parent")
    return out

ROKY_SCITANI = (1857, 1869, 1880, 1890, 1900, 1910, 1921)
STROP_ROKU = 500   # max. záznamů na jeden rok (5 stránek); větší obec bez zúžení má tisíce záznamů

def zaznamy_scitani(obec):
    """Záznamy s obcí v popisu, zúžené rokem sčítání v názvu (fond, …, rok) – jeden dotaz na rok místo celé obce."""
    vse, neuplne = {}, []
    for rok in ROKY_SCITANI:
        items, pocet = search(obec, name=str(rok), maxn=STROP_ROKU)
        vse.update((i["id"], i) for i in items)
        if (pocet or 0) > len(items):
            neuplne.append(f"{rok} ({len(items)} z {pocet})")
    return list(vse.values()), neuplne

def je_obec(popis, obec):
    """„Obec“, „Obec (…)“, „Obec - čp. 1-13“, „Obec čp. 1-48“ (bez pomlčky), „Obec: obvod č. I“ (1921)."""
    p, o = popis.strip().lower(), obec.lower()
    return p == o or bool(re.match(re.escape(o) + r"\s*([(\-,:]|č\.? ?p)", p))

def kandidati_scitani(items, obec):
    """Záznamy, které vypadají jako sčítací operát obce (popis = obec a rok na konci názvu, nebo „sčítání lidu“)."""
    out = []
    for i in items:
        p = (i.get("description") or "").lower()
        if (je_obec(p, obec) and re.search(r", 1[89]\d\d$", i["name"])) or ("sčítání lidu" in p and obec.lower() in p):
            out.append(i)
    return out

def radek_scitani(i, d):
    """(rok, popis, řádek výpisu) pro záznam i s detailem d, nebo None, když záznam není ze sčítání."""
    cesta = predkove(d)
    popis = "; ".join(r.strip() for r in (i.get("description") or "").splitlines() if r.strip())   # popis bývá víceřádkový
    rok = next((m.group(1) for c in cesta for m in [re.search(r"Sčítání lidu (1[89]\d\d)", c or "")] if m), None)
    if not rok and not any("sčítací" in (c or "").lower() for c in cesta) and "sčítání lidu" not in popis.lower():
        return None
    rok = rok or (re.search(r"(1[89]\d\d)", i["name"]) or [None, "?"])[1]
    snimku = sum(1 for dao in d.get("digitalObjects", []) for f in dao.get("files", []) if f.get("type") == "TILE")
    fond = i["name"].split(", inv", 1)[0].split(", poř", 1)[0]
    return rok, popis, (f'{i["id"]} | {rok} | {fond} › ' + " › ".join(c for c in reversed(cesta[:2]) if c)
                        + f" | {popis} | snímků {snimku}")

def scitani(obec):
    items, neuplne = zaznamy_scitani(obec)
    radky = [r for r in (radek_scitani(i, detail(i["id"])) for i in kandidati_scitani(items, obec)) if r]
    for _, _, r in sorted(radky):
        print(r)
    if neuplne:
        print(f"POZOR: výpis není úplný, ARON vrátil přes {STROP_ROKU} záznamů pro rok " + ", ".join(neuplne)
              + ". Zpřesni obec (např. „Obec,farnost“) nebo hledej ve stromu fondu Okresní úřad.", file=sys.stderr)
    if not radky:
        print(f"Sčítání pro „{obec}“ v ARONu nenalezeno. Zkus obec, ke které osada tehdy patřila, nebo okresní archiv.")

if __name__ == "__main__":
    SKEN = "--sken" in sys.argv
    argv = [a for a in sys.argv if a != "--sken"]
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    if len(argv) > 2 and argv[1] == "scitani":
        scitani(argv[2])
        sys.exit()
    desc = argv[1]
    name = argv[2] if len(argv) > 2 and argv[2] else "Sbírka matrik Východočeského kraje"
    maxn = int(argv[3]) if len(argv) > 3 else 500
    items, cnt = search(desc, name, maxn)
    print("count", cnt)
    if SKEN:
        import aron_img   # volume() ukládá do mezipaměti a jde přes brzdu; jeden dotaz na svazek
    for k, i in enumerate(sorted(items, key=lambda i: (place(i.get("description")), i["name"]))):
        n = i["name"].split(": ", 1)[-1]
        znacka = ""
        if SKEN and k < 40:
            try:
                pocet = len(aron_img.tiles_by_order(aron_img.volume(i["id"])))
                znacka = f" [{pocet} sn.]" if pocet else " [BEZ SNÍMKŮ]"
            except Exception as e:   # svazek, který ARON nezveřejňuje (404), nebo výpadek: značka, ne pád
                znacka = f" [snímky nezjištěny: {type(e).__name__}]"
        print(i["id"], "|", n.replace("Sbírka matrik Východočeského kraje, ", "") + znacka, "|", (i.get("description") or "")[:220])
    if SKEN and len(items) > 40:
        print(f"(snímky zjištěny jen u prvních 40 z {len(items)}; zúži hledání)")
