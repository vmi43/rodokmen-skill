"""Test of links to the full image and the original on the old-maps page (shared/template/web/src/pages/mapy.astro).

From the repository root, the `shared` folder is the argument:
  python3 -I tests/web/test_mapy_odkazy.py shared
Checks the page source only: Astro cannot be built without npm, so the look is verified in a browser separately.
"""
import os, re, sys

SHARED = os.path.abspath(sys.argv[1])
WEB = os.path.join(SHARED, "template", "web", "src")
VYSLEDKY = []


def check(nazev, ok, detail=""):
    VYSLEDKY.append(ok)
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f" – {detail}"))


def cti(*cesta):
    p = os.path.join(WEB, *cesta)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


m = cti("pages", "mapy.astro")
css = cti("styles", "domy.css")
popisek = re.search(r"<figcaption>.*?</figcaption>", m, re.S)
popisek = popisek.group(0) if popisek else ""

check("pod mapou odkaz „Plné rozlišení“ na plný obrázek", "Plné rozlišení</a>" in popisek and "href={plne(m)}" in popisek)
check("odkaz „Originál u zdroje“ jen s vyplněným url",
      "{m.url && <a href={m.url}" in popisek and "Originál u zdroje</a>" in popisek)
check("zdroj zůstane jako prostý text, ne odkaz", "Zdroj: {m.source}</span>" in popisek and "{m.source}</a>" not in popisek)
check("odkazy na jiný web se otevřou v nové kartě s noopener",
      all('target="_blank" rel="noopener"' in a for a in re.findall(r"<a [^>]*href=\{(?:m\.url|plne\(m\))\}[^>]*>", m)))
check("plné rozlišení ze zdroje/, když existuje, jinak výřez",
      "const plne = (m) => (m.full ? `/zdroje/${m.img}.jpg` : `/img/${m.img}.jpg`);" in m)
check("výběr mapy v porovnání nese url (data-u u obou seznamů)", m.count("data-u={m.url}") == 2)
check("v porovnání odkaz „originál“, skrytý bez url", 'hidden={!m.url}>originál</a>' in m)
check("skript při změně výběru přepne název i odkaz na originál",
      "u.hidden = !o.u;" in m and "u.href = o.u" in m and "vyber(a, ia, 0)" in m and "vyber(b, ib, 1)" in m)
check("staré značky data-na/data-nb zmizely (skript by na ně sahal naprázdno)", "data-na" not in m and "data-nb" not in m)
check("porovnání vedle sebe má třídu cmp-2", "overlay ? 'cmp' : 'cmp cmp-2'" in m)
check("porovnávač se vejde na výšku okna (--ar ze skriptu i v CSS)",
      "setProperty('--ar'" in m and "var(--ar, 100)" in css and ".cmp-2 :is(" in css)
check("styl odkazů pod mapou (.map-links)", ".map-links {" in css)

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} kontrol prošlo")
sys.exit(0 if all(VYSLEDKY) else 1)
