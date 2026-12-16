"""Test galerie fotek: upozornění k polím `skupina`, `poradi`, `par`, `format` (platnost.chyby_galerie)
a seskupování v components/Fotky.astro (skupiny, dvojice tehdy–dnes, pořadí prohlížeče).

Z kořene repozitáře, složka `shared` je argument:
  python3 -I tests/web/test_galerie.py shared
  (Windows: python -I -X utf8 …)
Seskupování se zkouší v Node na kódu z hlavičky komponenty (bez Astra a npm); bez `node` se ta část přeskočí.
"""
import json, os, re, shutil, subprocess, sys

SHARED = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(SHARED, "tools"))
import platnost  # noqa: E402

VYSLEDKY = []


def pripad(nazev, ok, detail=""):
    VYSLEDKY.append(bool(ok))
    print(("OK  " if ok else "SELHÁNÍ ") + nazev)
    if not ok and detail:
        print("    " + str(detail))


DOK = [{"img": "a", "par": "b", "skupina": "tehdy"}, {"img": "b"}, {"img": "c", "par": "x"}, {"img": "d", "par": "d"},
       {"img": "e", "skupina": "nic"}, {"img": "f", "poradi": "1"}, {"img": "g", "format": "vyska"}, {"img": "h", "poradi": 3}]
ch = platnost.chyby_galerie(DOK, [{"id": "tehdy", "nazev": "Tehdy a dnes"}])
pripad("chyby_galerie hlásí par mimo seznam, par na sebe, neznámou skupinu, text v poradi a jiný format",
       len(ch) == 5 and all(any(f"dokument {i}:" in c for c in ch) for i in "cdefg"), ch)
pripad("chyby_galerie bez galerie.skupiny skupinu nehlásí",
       not any("skupina" in c for c in platnost.chyby_galerie([{"img": "e", "skupina": "nic"}], [])))
pripad("galerie_snimku bez polí vrací {} (export jako dřív)", platnost.galerie_snimku({"img": "a", "popis": "x"}) == {})

# Seskupování z hlavičky Fotky.astro: kód mezi „const skupiny“ a koncem hlavičky, data.js nahrazené proměnnými.
astro = open(os.path.join(SHARED, "template", "web", "src", "components", "Fotky.astro"), encoding="utf-8").read()
hlava = astro.split("---")[1]
kod = hlava[hlava.index("const skupiny"):]


def skupiny(items, docs=(), sk=()):
    js = ("const items = %s, docs = %s, config = {galerie: {skupiny: %s}};\n%s\n"
          "console.log(JSON.stringify({groups: groups.map((g) => [g.key, g.items.map((d) => [d.img, d.pairDoc?.img ?? null, d.i, d.pi ?? null])]),"
          " snimky: snimky.map((s) => [s.d.img, s.stitek ?? null]), nadpisy}));"
          % (json.dumps(items), json.dumps(list(docs)), json.dumps(list(sk)), kod))
    p = subprocess.run(["node", "-e", js], capture_output=True, text=True)
    return json.loads(p.stdout) if p.returncode == 0 else {"chyba": p.stderr}


if shutil.which("node"):
    r = skupiny([{"img": "a"}, {"img": "b"}])
    pripad("bez skupin a dvojic jedna mřížka bez nadpisů v původním pořadí",
           r.get("groups") == [["dalsi", [["a", None, 0, None], ["b", None, 1, None]]]] and r.get("nadpisy") is False, r)
    r = skupiny([{"img": "x"}, {"img": "a", "pair": "b", "group": "t"}, {"img": "b", "group": "t"}], sk=[{"id": "t"}])
    pripad("dvojice: druhá fotka zvlášť nezůstane, skupina z galerie.skupiny jde první, prohlížeč tehdy–dnes",
           r.get("groups") == [["t", [["a", "b", 0, 1]]], ["dalsi", [["x", None, 2, None]]]]
           and r.get("snimky") == [["a", "tehdy"], ["b", "dnes"], ["x", None]] and r.get("nadpisy") is True, r)
    r = skupiny([{"img": "a", "pair": "b"}], docs=[{"img": "b", "caption": "dnes"}])
    pripad("druhá fotka dvojice se najde i mimo stránku (docs celého webu)",
           r.get("groups") == [["dalsi", [["a", "b", 0, 1]]]], r)
    r = skupiny([{"img": "a", "pair": "b"}, {"img": "b", "pair": "a"}])
    pripad("vzájemná dvojice se ukáže jednou, ne vůbec", len(r.get("groups", [[0, []]])[0][1]) == 1, r)
    r = skupiny([{"img": "s"}, {"img": "a", "pair": "b"}, {"img": "b"}])
    pripad("ve skupině dvojice před mřížkou i v prohlížeči",
           r.get("snimky") == [["a", "tehdy"], ["b", "dnes"], ["s", None]], r)
    r = skupiny([{"img": "c", "order": 3}, {"img": "a", "order": 1}, {"img": "b"}])
    pripad("poradi řadí, bez něj na konec", [x[0] for x in r.get("groups", [[0, []]])[0][1]] == ["a", "c", "b"], r)
else:
    print("PŘESKOČENO: seskupování (není node)")

print(f"\n{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
