"""Test of the word for the place of the web (web.json → pojmy) in shared/template/web/src/lib/pojmy.js and its warning
in shared/tools/kontrola.py.

From the repository root, the `shared` folder is the argument:
  python3 -I tests/web/test_pojmy.py shared
Needs only node (no npm install, no Astro build): pojmy.js has no imports.
"""
import json, os, shutil, subprocess, sys, tempfile

SHARED = os.path.abspath(sys.argv[1])
SRC = os.path.join(SHARED, "template", "web", "src")
POJMY = os.path.join(SRC, "lib", "pojmy.js")
VYSLEDKY = []
OBEC = {"misto": "obec", "misto_2": "obce", "stred": "návsi", "vlastni": False}


def check(nazev, ok, detail=""):
    VYSLEDKY.append(bool(ok))
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f" – {detail}"))


def pojmy(nastaveni):
    """pojmyMista(nastaveni) via node; returns parsed result or the error text."""
    if not os.path.exists(POJMY):
        return f"chybí {POJMY}"
    kod = (f"const m = await import({json.dumps('file://' + POJMY)});"
           f"console.log(JSON.stringify([m.pojmyMista({json.dumps(nastaveni)}), m.velke('čtvrť')]));")
    p = subprocess.run(["node", "--input-type=module", "-e", kod], capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        return p.stderr.strip()
    v, velke = json.loads(p.stdout)
    return v if velke == "Čtvrť" else f"velke: {velke}"


def kontrola(nastaveni):
    """Output of kontrola.py in a minimal project with the given pojmy."""
    with tempfile.TemporaryDirectory(prefix="pojmy_") as tmp:
        for d in ("data", "tools"):
            os.makedirs(os.path.join(tmp, d))
        with open(os.path.join(tmp, "data", "osoby.py"), "w", encoding="utf-8") as f:
            f.write("P = {1: dict(n='Jan Novák', st='fam')}\n")
        with open(os.path.join(tmp, "data", "web.json"), "w", encoding="utf-8") as f:
            json.dump({"nazev": "Test", "prihlaseni": {"odpoved": "lipa"}, "pojmy": nastaveni}, f)
        for n in ("kontrola.py", "platnost.py"):
            shutil.copy(os.path.join(SHARED, "tools", n), os.path.join(tmp, "tools", n))
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(tmp, "tools", "kontrola.py")],
                           capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr


for spatne in (None, {}, [], "osada", {"misto": 5, "misto_2": None}):
    v = pojmy(spatne)
    check(f"bez platného nastavení {json.dumps(spatne, ensure_ascii=False)} zůstane obec", v == OBEC, v)
v = pojmy({"misto": " osada ", "misto_2": "osady", "stred": "kapličky"})
check("osada se středem", v == {"misto": "osada", "misto_2": "osady", "stred": "kapličky", "vlastni": True}, v)
v = pojmy({"misto": "čtvrť", "misto_2": "čtvrti"})
check("bez stred se měří od středu místa", isinstance(v, dict) and v["stred"] == "středu čtvrti", v)
v = pojmy({"stred": "náměstí"})
check("samotný stred změní jen vzdálenost", v == {**OBEC, "stred": "náměstí"}, v)
for pul in ({"misto": "osada"}, {"misto_2": "osady"}):
    v = pojmy(pul)
    check(f"jen {list(pul)[0]} web nepoužije, tvary se nemíchají", v == OBEC, v)

for nast, hlaska in (({"misto": "osada"}, "pojmy.misto je vyplněné, pojmy.misto_2 ne"),
                     ({"misto_2": "osady", "misto": " "}, "pojmy.misto_2 je vyplněné, pojmy.misto ne"),
                     ({"misto": "osada", "misto_2": "osady"}, None), ({"stred": "náměstí"}, None), ("osada", None)):
    rc, out = kontrola(nast)
    ok = rc == 0 and (hlaska in out if hlaska else "pojmy." not in out)
    check(f"kontrola {json.dumps(nast, ensure_ascii=False)}: {'upozorní' if hlaska else 'nic nehlásí'}", ok, out)

for soubor in ("layouts/Base.astro", "pages/index.astro", "pages/domy.astro", "pages/obec.astro", "pages/mapy.astro",
               "pages/pribehy/[slug].astro", "components/HouseMap.astro", "lib/places.js"):
    with open(os.path.join(SRC, soubor), encoding="utf-8") as f:
        check(f"{soubor} bere slovo z pojmy", "pojmy." in f.read())

print(f"\n{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
