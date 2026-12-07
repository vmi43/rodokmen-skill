"""Test odkazů do ARONu: aron_img.py link a opravit-odkazy – offline, na popisu svazku v mezipaměti.

Z kořene repozitáře:
  python3 -I tests/aron/test_odkazy.py shared/tools
Na archiv nechodí: popis svazku leží v pracovni/.cache_aron/ dočasného projektu, nástroj ho tam najde a nestahuje.
Prohlížeč ARONu najde snímek jen podle souboru TILE; odkaz s id souboru PUBLISHED otevře knihu na prvním snímku
(sarsonj/rodokmen-skill PR #89).
"""
import json, os, shutil, subprocess, sys, tempfile

TOOLS = os.path.abspath(sys.argv[1])
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:800]}", flush=True)


APU = "3c5b5b19-0000-4000-8000-000000000001"
VADNY = "3c5b5b19-0000-4000-8000-000000000002"   # popis v mezipaměti poškozený → „nevím“, bez sítě
URL = "https://aron.vychodoceskearchivy.cz/apu/{}/dao/{}/file/{}"
VOL = {"id": APU, "name": "Fara Holice: N 1800-1830", "digitalObjects": [
    {"id": "dao-pub", "files": [{"id": f"pub-{n}", "type": "PUBLISHED", "order": n} for n in (1, 2, 49)]},
    {"id": "dao-tile", "files": [{"id": f"tile-{n}", "type": "TILE", "order": n, "referencedFile": f"t{n}.dzi"}
                                 for n in (1, 2, 49)]},
]}
ZAZNAMY = [
    {"klic": "n1801_novak", "odkaz": URL.format(APU, "dao-pub", "pub-49"), "cs": "narozen"},
    {"klic": "n1802_svoboda", "odkaz": URL.format(APU, "dao-tile", "tile-2")},
    {"klic": "n1803_dvorak", "odkaz": URL.format(APU, "dao-pub", "pub-999")},
    {"klic": "n1804_cerny", "odkaz": URL.format(VADNY, "dao-pub", "pub-1")},
    {"klic": "n1805_jina", "odkaz": "https://www.portafontium.eu/iipimage/30000/x"},
    {"klic": "n1806_bez"},
]

d = tempfile.mkdtemp()
try:
    shutil.copytree(TOOLS, os.path.join(d, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
    os.makedirs(os.path.join(d, "data"))
    open(os.path.join(d, "data", "STAV.md"), "w").write("# Stav\n")
    zpath = os.path.join(d, "data", "zaznamy.json")
    with open(zpath, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ZAZNAMY, f, ensure_ascii=False, indent=1)
    puvodni = open(zpath, encoding="utf-8").read()
    cache = os.path.join(d, "pracovni", ".cache_aron")
    os.makedirs(cache)
    json.dump(VOL, open(os.path.join(cache, APU + ".json"), "w", encoding="utf-8"))
    open(os.path.join(cache, VADNY + ".json"), "w").write("{nejde")

    def run(*a):
        r = subprocess.run([sys.executable, "-I", os.path.join(d, "tools", "aron_img.py"), *a], cwd=d,
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        return r.returncode, r.stdout + r.stderr

    rc, out = run(APU, "link", "49")
    check("link vede na soubor TILE (i v jiném digitálním objektu)", rc == 0 and out.strip() == URL.format(APU, "dao-tile", "tile-49"), out)
    rc, out = run(APU, "link", "7")
    check("link na chybějící snímek: hláška s rozsahem, ne traceback", rc != 0 and "1–49" in out and "Traceback" not in out, out)

    rc, out = run("opravit-odkazy")
    check("náhled: rc 0", rc == 0, out)
    check("náhled: navrhne opravu PUBLISHED → TILE téhož snímku",
          f"opravit: n1801_novak (snímek 49) → {URL.format(APU, 'dao-tile', 'tile-49')}" in out, out)
    check("náhled: soubor mimo svazek a nečitelný svazek jsou „nevím“",
          "nevím: n1803_dvorak" in out and "nevím: n1804_cerny" in out, out)
    check("náhled: souhrn 4 odkazy, 1 v pořádku, 1 k opravě, 2 nejasné",
          "odkazů na ARON: 4, v pořádku 1, k opravě 1, nejasné 2" in out, out)
    check("náhled nic nezapsal", open(zpath, encoding="utf-8").read() == puvodni)

    rc, out = run("opravit-odkazy", "--zapsat")
    nove = open(zpath, encoding="utf-8").read()
    data = json.loads(nove)
    check("--zapsat: rc 0 a souhrn „opraveno 1“", rc == 0 and "opraveno 1" in out, out)
    check("--zapsat: odkaz opravený, ostatní pole zápisu zůstala",
          data[0] == {"klic": "n1801_novak", "odkaz": URL.format(APU, "dao-tile", "tile-49"), "cs": "narozen"}, data[0])
    zmenene = [(a, b) for a, b in zip(puvodni.splitlines(), nove.splitlines()) if a != b]
    check("--zapsat: v souboru se změnil jen jeden řádek (formát zůstal)",
          len(puvodni.splitlines()) == len(nove.splitlines()) and len(zmenene) == 1 and "tile-49" in zmenene[0][1], zmenene)
    rc, out = run("opravit-odkazy")
    check("po opravě už není co opravovat", rc == 0 and "v pořádku 2, k opravě 0" in out, out)
finally:
    shutil.rmtree(d)

print(f"\n{sum(vysledky)}/{len(vysledky)} OK")
sys.exit(0 if all(vysledky) else 1)
