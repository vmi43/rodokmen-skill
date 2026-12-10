"""reference/podminky.md must not promise a tool where tools/podminky.json forbids it. Without network.

podminky.md is the table for people, podminky.json the same table for tools (slusne.py reads it).
A row whose "Čtení" says "Nástroj" needs at least one domain of the same archive or portal
(same name before " (") that a tool may query or download from; domains marked "ukončen"
(a closed portal) don't count. Rows without a matching domain are skipped.

Z kořene repozitáře:  python3 -I tests/podminky/test_podminky_md.py
Jiný kořen (ověření opačným směrem):  python3 -I tests/podminky/test_podminky_md.py <kořen>
"""
import json, os, sys

KOREN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:500]}", flush=True)


def jmeno(text):
    return text.split(" (")[0].strip()


portaly = json.load(open(os.path.join(KOREN, "shared", "tools", "podminky.json"), encoding="utf-8"))["portaly"]
povoleno = {}  # jméno archivu → smí nástroj aspoň na jednu doménu
for domena, p in portaly.items():
    if "ukončen" in p.get("nazev", ""):
        continue
    j = jmeno(p.get("nazev", ""))
    povoleno[j] = povoleno.get(j, False) or bool(p.get("dotazy")) or bool(p.get("obrazky"))

radky = []
for r in open(os.path.join(KOREN, "shared", "reference", "podminky.md"), encoding="utf-8"):
    bunky = [b.strip() for b in r.strip().strip("|").split("|")]
    if r.startswith("|") and len(bunky) >= 2 and not set(bunky[0]) <= set("-") and bunky[1] != "Čtení":
        radky.append((bunky[0], bunky[1]))

check("tabulky v podminky.md nalezeny", len(radky) >= 20, len(radky))
porovnano = set()
for nazev, cteni in radky:
    j = jmeno(nazev)
    if j not in povoleno:
        continue
    porovnano.add(j)
    if cteni.startswith("Nástroj"):
        check(f"{nazev}: „{cteni}“ a podminky.json nástroj pouští", povoleno[j],
              "podminky.json nástroji zakazuje všechny domény tohoto archivu – Čtení má být V prohlížeči nebo Ručně")
    else:
        check(f"{nazev}: „{cteni}“", True)

for nutne in ("SOA Praha", "SOA Litoměřice", "ZA Opava", "Archiv hl. m. Prahy", "SOA Třeboň"):
    check(f"řádek {nutne} porovnán s podminky.json", nutne in porovnano, sorted(porovnano))

print(f"\n{sum(vysledky)}/{len(vysledky)} OK")
sys.exit(0 if all(vysledky) else 1)
