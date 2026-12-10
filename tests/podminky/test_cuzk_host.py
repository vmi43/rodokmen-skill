"""ČÚZK services are reached only through ags.cuzk.gov.cz. Without network.

The old host ags.cuzk.cz still answered on 2026-12-10, but the archive already lives on ags.cuzk.gov.cz and the previous
archive address disappeared without a redirect. Tools, the web template and the guides must use the new host, so that a
sandbox needs one allowed host and nothing breaks when the old one goes. tools/podminky.json keeps the old host on
purpose: images saved earlier in projects carry its URL and must still get their rules.

Z kořene repozitáře:  python3 -I tests/podminky/test_cuzk_host.py
Jiný kořen (ověření opačným směrem):  python3 -I tests/podminky/test_cuzk_host.py <kořen>
"""
import json, os, sys

KOREN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STARY = "ags.cuzk.cz"
NOVY = "ags.cuzk.gov.cz"
PRIPONY = (".py", ".md", ".astro", ".js", ".mjs", ".ts", ".json", ".yaml", ".yml")
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:500]}", flush=True)


def soubory(*slozky):
    for slozka in slozky:
        for koren, adresare, jmena in os.walk(os.path.join(KOREN, slozka)):
            adresare[:] = [a for a in adresare if a not in ("node_modules", ".git", "__pycache__")]
            for j in jmena:
                if j.endswith(PRIPONY):
                    yield os.path.join(koren, j)


podminky = os.path.join(KOREN, "shared", "tools", "podminky.json")
nalezy, prohledano = [], 0
for cesta in soubory("shared", "skills"):
    if cesta == podminky:
        continue
    prohledano += 1
    for c, radek in enumerate(open(cesta, encoding="utf-8", errors="replace"), 1):
        if STARY in radek:
            nalezy.append(f"{os.path.relpath(cesta, KOREN)}:{c}")

check("prohledáno aspoň 20 souborů (hledání by starou adresu našlo)", prohledano >= 20, prohledano)
check(f"žádný nástroj, šablona ani návod nepoužívá {STARY}", not nalezy, ", ".join(nalezy))


def obsahuje(cesta, text):
    return text in open(os.path.join(KOREN, *cesta.split("/")), encoding="utf-8").read()


check("mista.py: RÚIAN na novém hostu", obsahuje("shared/tools/mista.py", f"https://{NOVY}/arcgis/rest/services/RUIAN/"))
check("cuzk_archiv.py: RÚIAN na novém hostu",
      obsahuje("shared/tools/cuzk_archiv.py", f"https://{NOVY}/arcgis/rest/services/RUIAN/"))
check("HouseMap.astro: ortofoto na novém hostu",
      obsahuje("shared/template/web/src/components/HouseMap.astro", f"https://{NOVY}/arcgis1/services/ORTOFOTO/"))

portaly = json.load(open(podminky, encoding="utf-8"))["portaly"]
check(f"podminky.json zná {NOVY}", NOVY in portaly)
check(f"podminky.json zná i {STARY} (staré odkazy v projektech)", STARY in portaly)
if NOVY in portaly and STARY in portaly:
    klice = ("dotazy", "obrazky", "vyrez")
    check("pravidla obou hostů jsou stejná", all(portaly[NOVY].get(k) == portaly[STARY].get(k) for k in klice)
          and [v.get("vyrez") for v in portaly[NOVY].get("vyjimky", [])]
          == [v.get("vyrez") for v in portaly[STARY].get("vyjimky", [])],
          {k: (portaly[NOVY].get(k), portaly[STARY].get(k)) for k in klice})

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
