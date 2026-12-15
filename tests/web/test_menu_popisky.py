"""Test of menu label overrides (web.json → menu.popisky) and extra items (menu.navic) in shared/template/web/src/lib/menu.js.

From the repository root, the `shared` folder is the argument:
  python3 -I tests/web/test_menu_popisky.py shared
Needs only node (no npm install, no Astro build): menu.js has no imports.
"""
import json, os, subprocess, sys

SHARED = os.path.abspath(sys.argv[1])
MENU = os.path.join(SHARED, "template", "web", "src", "lib", "menu.js")
BASE = os.path.join(SHARED, "template", "web", "src", "layouts", "Base.astro")
VYSLEDKY = []

GROUPS = [[["/", "Úvod"], ["/pribehy/", "Příběh rodu"]], [["/zapisy/", "Zápisy"], ["/hledat/", "Hledat"]]]


def check(nazev, ok, detail=""):
    VYSLEDKY.append(ok)
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f" – {detail}"))


def spust(menu):
    """sPopisky(GROUPS, menu) from menu.js via node; returns parsed result or the error text."""
    if not os.path.exists(MENU):
        return f"chybí {MENU}"
    kod = (f"const m = await import({json.dumps('file://' + MENU)});"
           f"console.log(JSON.stringify(m.sPopisky({json.dumps(GROUPS)}, {json.dumps(menu)})));")
    p = subprocess.run(["node", "--input-type=module", "-e", kod], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 else p.stderr.strip()


def popisky(vysledek):
    return [label for g in vysledek for _, label in g] if isinstance(vysledek, list) else vysledek


check("bez menu zůstanou výchozí popisky", popisky(spust(None)) == ["Úvod", "Příběh rodu", "Zápisy", "Hledat"],
      spust(None))
v = spust({"popisky": {"/zapisy/": "  Prameny ", "/pribehy/": "Příběh mlýna"}})
check("popisek podle adresy přepíše výchozí, i příběh (ořízne mezery)",
      popisky(v) == ["Úvod", "Příběh mlýna", "Prameny", "Hledat"], v)
v = spust({"popisky": {"/zapisy/": "", "/hledat/": 5, "/": None}})
check("prázdný nebo netextový popisek se nepoužije", popisky(v) == ["Úvod", "Příběh rodu", "Zápisy", "Hledat"], v)
v = spust({"popisky": {"/novy/": "Nová"}})
check("neznámá adresa nepřidá položku", popisky(v) == ["Úvod", "Příběh rodu", "Zápisy", "Hledat"], v)
for spatne in ({"popisky": ["Prameny"]}, {"popisky": "Prameny"}, "x", []):
    v = spust(spatne)
    check(f"chybný tvar {json.dumps(spatne, ensure_ascii=False)} web nerozbije",
          popisky(v) == ["Úvod", "Příběh rodu", "Zápisy", "Hledat"], v)
v = spust({"popisky": {"/zapisy/": "Prameny"}})
check("adresy položek zůstanou", isinstance(v, list) and [u for g in v for u, _ in g] == ["/", "/pribehy/", "/zapisy/", "/hledat/"], v)

base = open(BASE, encoding="utf-8").read()
check("Base.astro předává config.menu do sNavic a sPopisky", "sPopisky(sNavic([" in base and "], config.menu), config.menu);" in base)


def navic(polozky, groups=GROUPS, **menu):
    """Addresses by group after sPopisky(sNavic(groups, menu), menu), as Base.astro calls it; or the error text."""
    m = {"navic": polozky, **menu}
    kod = (f"const m = await import({json.dumps('file://' + MENU)}); const menu = {json.dumps(m)};"
           f"console.log(JSON.stringify(m.sPopisky(m.sNavic({json.dumps(groups)}, menu), menu)));")
    p = subprocess.run(["node", "--input-type=module", "-e", kod], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 else p.stderr.strip()


def adresy(v):
    return [[u for u, _ in g] for g in v] if isinstance(v, list) else v


A, B, C = ({"url": f"/{x}/", "nazev": x.upper(), "za": "/zapisy/"} for x in "abc")
v = navic([A])
check("navic: položka jde hned za adresu v za", adresy(v) == [["/", "/pribehy/"], ["/zapisy/", "/a/", "/hledat/"]]
      and v[1][1] == ["/a/", "A"], v)
v = navic([A, B, C])
check("navic: víc položek za stejnou adresou drží pořadí zápisu", adresy(v)[1] == ["/zapisy/", "/a/", "/b/", "/c/", "/hledat/"], v)
v = navic([A, {**B, "za": "/a/"}, C])
check("navic: za může být i vlastní položka, další jde až za ni", adresy(v)[1] == ["/zapisy/", "/a/", "/b/", "/c/", "/hledat/"], v)
v = navic([{"url": "/a/", "nazev": "A"}, {**B, "za": "/neni/"}])
check("navic: bez za nebo s neznámým za na konec první skupiny", adresy(v) == [["/", "/pribehy/", "/a/", "/b/"], ["/zapisy/", "/hledat/"]], v)
v = navic([A], [GROUPS[0], [["/obec/", "Obec"]], GROUPS[1]])
check("navic: přidaná skupina (dům) položku nepřesune", adresy(v)[2] == ["/zapisy/", "/a/", "/hledat/"], v)
v = navic([A], popisky={"/a/": "Sousedé"})
check("navic: popisky platí i pro vlastní položku", isinstance(v, list) and v[1][1] == ["/a/", "Sousedé"], v)
VYCHOZI = [["/", "/pribehy/"], ["/zapisy/", "/hledat/"]]
for spatne in ("x", {}, None, [None, 5, {"url": "/a/"}, {"nazev": "A"}]):
    v = navic(spatne)
    check(f"navic: chybný tvar {json.dumps(spatne)} web nerozbije", adresy(v) == VYCHOZI, v)
v = navic([{**A, "za": "/a/"}, {**A, "za": "/a/"}, {**B, "za": "/a/"}])
check("navic: odkaz sám na sebe se nezacyklí", isinstance(v, list) and sum(map(len, v)) == 7, v)

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} prošlo")
sys.exit(0 if all(VYSLEDKY) else 1)
