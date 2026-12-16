"""Test of footnotes on the web: export_web.prameny_do_poznamek and the template wiring.

From the repository root, the `shared` folder is the argument:
  python3 -I tests/web/test_poznamky.py shared
No network, no Astro build. First four cases come from dejiny-domu-skill (tests/test_prameny_poznamky.py, eb7e19c).
"""
import ast, json, os, re, sys

SHARED = os.path.abspath(sys.argv[1])
EXPORT = os.path.join(SHARED, "tools", "export_web.py")
WEB = os.path.join(SHARED, "template", "web")
VYSLEDKY = []


def check(nazev, ok, detail=""):
    VYSLEDKY.append(bool(ok))
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f" – {detail!r}"))


def cti(*cesta):
    with open(os.path.join(WEB, *cesta), encoding="utf-8") as fh:
        return fh.read()


# export_web.py looks for a project on import, so take only the needed definitions from its source
with open(EXPORT, encoding="utf-8") as fh:
    zdroj = fh.read()
uzly = [n for n in ast.parse(zdroj).body
        if (isinstance(n, ast.FunctionDef) and n.name == "prameny_do_poznamek")
        or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("ODKAZ_NA_PRAMEN", "KONEC_VETY", "POKRACUJE") for t in n.targets))]
ns = {"re": re}
exec(compile(ast.Module(body=uzly, type_ignores=[]), EXPORT, "exec"), ns)
f = ns.get("prameny_do_poznamek", lambda md: "funkce chybí")

out = f("Ves vyhořela. [Noviny](/zdroj/pozar/) Pak ji obnovili. [Kniha](https://ndk.cz/x)\n")
check("odkaz za větou → poznámka", "Ves vyhořela.[^pramen-1] Pak ji obnovili.[^pramen-2]" in out
      and "[^pramen-1]: [Noviny](/zdroj/pozar/)" in out and "[^pramen-2]: [Kniha](https://ndk.cz/x)" in out, out)
out = f("Text. [A](/zdroj/a/) · [B](/zdroj/b/)\n")
check("víc pramenů za sebou bez oddělovače", "Text.[^pramen-1][^pramen-2]\n" in out, out)
out = f("**Dům shořel.** [A](/zdroj/a/)\n")
check("tučná věta", "**Dům shořel.**[^pramen-1]\n" in out, out)
out = f("---\ntitle: X\n---\nText.[^1] Konec. [A](/zdroj/a/)\n\n[^1]: ručně\n")
check("ruční a automatické poznámky vedle sebe", out.startswith("---\ntitle: X\n---\nText.[^1] Konec.[^pramen-1]\n") and "[^1]: ručně\n" in out, out)
for nazev, md in (
        ("odkaz uprostřed věty a stránky webu zůstanou", "Podle [zápisu](/zdroj/a/) z roku 1900 stál [dům čp. 3](/dum/3/). [Celý příběh →](/pribehy/obec/)\n"),
        ("poznámky, nadpisy a obrázky se nemění", "---\ntitle: X\n---\n# Nadpis. [A](/zdroj/a/)\nText.[^1]\n\n[^1]: [Mapa](/zdroj/m/)\n![obr](https://x/y.jpg)\n"),
        ("zkratka s tečkou není konec věty", "Viz např. [zápis](/zdroj/a/) z roku 1750.\n"),
        ("zkratka, věta pokračuje na dalším řádku", "Viz např. [zápis](/zdroj/a/)\nz roku 1750.\n"),
        ("závorka uprostřed věty", "V létě (1750) [gruntovní kniha](/zdroj/a/) uvádí cenu.\n"),
        ("odkaz na konci věty před tečkou", "Viz fol. [12](/zdroj/a/).\n"),
        ("seznam odkazů", "- [A](/zdroj/a/)\n- [B](https://x.cz/)\n")):
    check(nazev, f(md) == md, f(md))

check("export volá převod u hlavního příběhu, dalších příběhů a zajímavostí", zdroj.count("prameny_do_poznamek(") == 4, zdroj.count("prameny_do_poznamek("))
pkg, lock = json.loads(cti("package.json")), json.loads(cti("package-lock.json"))
verze = pkg["dependencies"].get("@astrojs/markdown-satteri")
check("balíček je v package.json i v lockfile stejně", verze and verze == lock["packages"][""]["dependencies"].get("@astrojs/markdown-satteri"), verze)
check("astro.config.mjs má české popisky", "label: 'Zdroje'" in cti("astro.config.mjs"))
check("Base.astro sbaluje prameny", "section[data-footnotes]" in cti("src", "layouts", "Base.astro"))
css = cti("src", "styles", "global.css")
check("skok na pramen neskončí pod přilepenou lištou", re.search(r"\.prose \.footnotes li \{[^}]*scroll-margin-top", css))
check("dlouhá adresa v textu se zalomí", re.search(r"\.prose \{[^}]*overflow-wrap", css))

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} prošlo")
sys.exit(0 if all(VYSLEDKY) else 1)
