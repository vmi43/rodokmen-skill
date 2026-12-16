#!/usr/bin/env python3
"""Přehled stažených knih pro člověka → data/stazene_svazky.md (tabulka po archivech a farnostech). Bez sítě.

Použití (z kořene projektu): python3 -I tools/prehled_svazku.py
Uživatel v něm před stažením knihy najde, jestli ji už má. Bere data/svazky.json (co je v evidenci), složky v knihy/
a pracovni/ (co je opravdu na disku) a data/ke_stazeni.md (co na stažení čeká). Soubor se vždy vyrobí celý znovu,
ručně ho neupravuj. Po zařazení knih ho sám pouští zarad.py.

Farnost se bere z názvu svazku („Lhota 5, N 1800–1850“ → Lhota), u ARON svazku bez obce v názvu z názvu složky.
Má-li být jiná (osada pod farností), dej svazku ve svazky.json pole `farnost`: zapis.py svazky <klíč> … --sloucit.

Původ: skript uživatele z projektu rodokmenu (2026-11-29), zobecněný na všechny archivy.
"""
import datetime, json, os, re, sys, unicodedata
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "stazene_svazky.md")
SNIMEK = re.compile(r"^s?\d+\.(jpe?g|png)$", re.I)


def pocet_snimku(slozka):
    return sum(1 for f in os.listdir(slozka) if SNIMEK.match(f))


def slozky(klice):
    """({klíč svazku: (složka, počet snímků)}, [(složka, počet)] knih bez záznamu). knihy/ má přednost před pracovni/."""
    mam, cizi = {}, []
    podle_delky = sorted(klice, key=len, reverse=True)   # ebad_a_12 dřív než ebad_a_1
    for kde in ("knihy", "pracovni"):
        d = os.path.join(ROOT, kde)
        for jmeno in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            cesta = os.path.join(d, jmeno)
            if jmeno.startswith(".") or not os.path.isdir(cesta):
                continue
            holy = re.sub(r"^aron_(?=[0-9a-f]{8}(?:_|$))", "", jmeno)   # ARON: ve svazky.json je klíč bez předpony
            k = next((k for k in podle_delky if holy == k or holy.startswith(k + "_")), None)
            n = pocet_snimku(cesta)
            if k is None:
                if jmeno.endswith("_manual") or os.path.exists(os.path.join(cesta, "obsah.txt")):
                    cizi.append((f"{kde}/{jmeno}", n))
            elif k not in mam or (mam[k][0].startswith(kde) and n > mam[k][1]):
                mam[k] = (f"{kde}/{jmeno}", n)
    return mam, cizi


def druh(text):
    t = text.lower()
    return ", ".join(z for slovo, z in (("narozen", "N"), ("oddan", "O"), ("zemřel", "Z"), ("rejstřík", "rejstřík"), ("index", "rejstřík"))
                     if slovo in t and not (slovo == "index" and "rejstřík" in t))


def popis_svazku(v, slozka):
    """(farnost, kniha a obsah)."""
    svazek = str(v.get("svazek") or "?")
    nazev, _, obsah = svazek.partition(", ")
    sign = re.search(r"sign\.?:\s*([\w/.-]+)", svazek)
    if re.match(r"sbírka matrik|sign\.", nazev, re.I):   # ARON bez obce v názvu: obec je v názvu složky
        m = re.match(r"aron_[0-9a-f]{8}_(.+?)_manual$", os.path.basename(slozka or ""))
        nazev = m[1].replace("_", " ").capitalize() if m and not m[1].startswith("sbirka_matrik") else (f"sign. {sign[1]}" if sign else nazev)
        leta = re.search(r"(?:\d{1,2}\.)?\d{4}\s*[-–]\s*(?:\d{1,2}\.)?\d{4}", svazek)
        obsah = " ".join(x for x in (druh(svazek + " " + str(v.get("popis") or "")), leta[0] if leta else "") if x)
    elif not re.search(r"\b[NOZ]\b|narozen|oddan|zemřel", obsah):   # druh knihy bývá jen v popisu („matrika NAROZENÝCH, …“)
        obsah = " | ".join(x for x in (druh(svazek + " " + str(v.get("popis") or "")), obsah) if x)
    farnost = v.get("farnost") or re.sub(r"\s+\d+\w*$", "", nazev.split(" – ")[0])
    return farnost, nazev + (f": {obsah}" if obsah else "")


def cekaji():
    """Neodškrtnuté řádky data/ke_stazeni.md jako (kniha, roky, proč) podle záhlaví tabulky."""
    cesta, out, hlava = os.path.join(DATA, "ke_stazeni.md"), [], None
    for r in open(cesta, encoding="utf-8-sig") if os.path.exists(cesta) else []:
        if not r.lstrip().startswith("|"):
            hlava = None
            continue
        b = [x.strip() for x in re.split(r"(?<!\\)\|", r.strip())]
        if "Stav" in b and "Kniha" in b:
            hlava = b
        elif hlava and len(b) == len(hlava) and b[hlava.index("Stav")].startswith("[ ]"):
            out.append(tuple(b[hlava.index(s)] if s in hlava else "" for s in ("Kniha", "Roky", "Proč")))
    return out


def bez_hacku(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))


def bunka(x):
    return re.sub(r"(?<!\\)\|", "/", " ".join(str(x).split()))


def cislo(text):
    m = re.search(r"\d+", text)
    return int(m[0]) if m else 0


def main():
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    if not os.path.exists(os.path.join(DATA, "STAV.md")):
        sys.exit(f"{ROOT} není složka projektu (chybí data/STAV.md). Spusť projektovou kopii z kořene projektu.")
    cesta = os.path.join(DATA, "svazky.json")
    svazky = json.load(open(cesta, encoding="utf-8-sig")) if os.path.exists(cesta) else {}
    mam, cizi = slozky(svazky)
    skupiny, knih, celych = {}, 0, 0
    for k, v in svazky.items():
        slozka, n = mam.get(k, ("", 0))
        celkem = v.get("snimku")
        if not n and not celkem:   # mapa, ortofoto, jednotlivý dokument – není to kniha ke stažení
            continue
        knih += 1
        if not n:
            stav = "jen v evidenci"
        elif not celkem:
            stav = f"{n} snímků, celkový počet neznámý"
        elif n < int(celkem):
            stav = f"neúplná ({n} z {celkem})"
        else:
            stav, celych = "celá", celych + 1
        farnost, kniha = popis_svazku(v, slozka)
        obce = re.sub(r"^.*?lokality:\s*", "", str(v.get("popis") or ""))
        skupiny.setdefault(str(v.get("archiv") or v.get("portal") or "Ostatní").split(" – ")[0], []).append(
            (farnost, cislo(kniha), kniha, celkem or "?", stav, obce, f"[otevřít]({v['url']})" if v.get("url") else "–", f"`{slozka}`" if slozka else "–"))
    out = ["# Stažené knihy", "",
           f"Vyrobil {datetime.date.today().isoformat()} nástroj `python3 -I tools/prehled_svazku.py`; ručně neupravovat, po zařazení knih se vyrobí znovu.", "",
           "Než stáhnete knihu, najděte ji tu (podle obce, farnosti nebo čísla v adrese: `matrikaId/…`, u ARON kód za `/apu/`). "
           "**Stav:** *celá* = všechny snímky na disku; *neúplná* = jen část, stáhnout znovu celou; *jen v evidenci* = celá stažená není. "
           "N narození, O oddaní, Z zemřelí.", "", f"Celkem {knih} knih, z toho {celych} celých.", ""]
    for jmeno in sorted(skupiny):
        out += [f"## {jmeno}", "", "| Farnost / místo | Kniha a obsah | Snímků | Stav | Obce (podle archivu) | Odkaz | Složka |", "|---|---|---|---|---|---|---|"]
        for farnost, _, *zbytek in sorted(skupiny[jmeno], key=lambda r: (bez_hacku(r[0]), r[1], r[2])):
            out.append("| " + " | ".join(bunka(x) for x in (farnost, *zbytek)) + " |")
        out.append("")
    fronta = cekaji()
    out += ["## Ještě nestaženo (podle `data/ke_stazeni.md`)", ""]
    out += (["| Kniha | Roky | Proč |", "|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in fronta]) if fronta else ["Nic."]
    out.append("")
    if cizi:
        out += ["## Složky na disku bez záznamu ve `svazky.json`", "", "Zařadit: `python3 -I tools/zarad.py`", ""] + [f"- `{d}` ({n} snímků)" for d, n in cizi] + [""]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    print(f"data/stazene_svazky.md: {knih} knih ({celych} celých), {len(fronta)} čeká na stažení, {len(cizi)} nezařazených složek")


if __name__ == "__main__":
    main()
