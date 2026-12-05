"""Testy GEDCOM 7.0 v tools/ged_export.py (--verze 7, převod to_v7()).

Z kořene repozitáře:
  python3 -I tests/gedcom/test_ged_v7.py
Převod se zkouší na malém ručně psaném GEDCOM 5.5.1 a celý export na ukázkovém projektu (novy_projekt.py --ukazka).
Nic nestahuje.
"""
import importlib.util, os, re, shutil, subprocess, sys, tempfile, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(REPO, "shared", "tools")


def module(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TOOLS, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


gi = module("ged_import")
ge = module("ged_export")
vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


VZOR = """0 HEAD
1 SOUR RODOKMEN
1 GEDC
2 VERS 5.5.1
2 FORM LINEAGE-LINKED
1 CHAR UTF-8
1 LANG Czech
0 @I1@ INDI
1 NAME Jan /Novák/
1 RESN privacy
1 NOTE Dlouhá poznámka, která pokra
2 CONC čuje na dalším řádku
1 BIRT
2 DATE (asi o Velikonocích 1890)
2 SOUR @S1@
3 OBJE
4 FILE media/krest.jpg
5 FORM jpeg
4 TITL Křest Jana
4 _PRIM Y
1 DEAT
2 DATE ABT 1950
1 OBJE
2 FILE media/krest.jpg
3 FORM jpeg
2 TITL Křest Jana
1 _PHOTO_RIN MH:P1
2 _FILESIZE 10
1 FAMC @F1@
0 @S1@ SOUR
1 TITL @ farnost Holice
0 TRLR
"""

v7 = ge.to_v7(VZOR)
radky = v7.splitlines()
ok("hlavička: VERS 7.0", "2 VERS 7.0" in radky and "2 VERS 5.5.1" not in radky)
ok("hlavička: bez CHAR a GEDC.FORM", "1 CHAR UTF-8" not in radky and "2 FORM LINEAGE-LINKED" not in radky)
ok("hlavička: jazyk cs", "1 LANG cs" in radky)
ok("CONC spojeno do jednoho řádku", "1 NOTE Dlouhá poznámka, která pokračuje na dalším řádku" in radky
   and not any(" CONC " in r for r in radky))
ok("fráze data jako PHRASE", "2 DATE" in radky and "3 PHRASE asi o Velikonocích 1890" in radky)
ok("platné datum beze změny", "2 DATE ABT 1950" in radky)
ok("RESN velkými písmeny", "1 RESN PRIVACY" in radky)
ok("vložené OBJE jen jako odkaz", "3 OBJE @O1@" in radky and "1 OBJE @O1@" in radky
   and not any(re.fullmatch(r"[1-9]\d* OBJE", r) for r in radky))
obje = [i for i, r in enumerate(radky) if r == "0 @O1@ OBJE"]
ok("stejný obrázek = jeden záznam OBJE", len(obje) == 1 and sum(r.startswith("0 @O") for r in radky) == 1, v7)
ok("záznam OBJE: FILE, FORM jako MIME, TITL pod FILE",
   obje and radky[obje[0] + 1:obje[0] + 4] == ["1 FILE media/krest.jpg", "2 FORM image/jpeg", "2 TITL Křest Jana"], v7)
ok("vlastní tagy _… vynechány i s podřízenými", not any(" _" in r for r in radky))
ok("úvodní @ v textu zdvojeno, odkazy ne", "1 TITL @@ farnost Holice" in radky and "2 SOUR @S1@" in radky
   and "1 FAMC @F1@" in radky)
ok("záznamy OBJE před TRLR", radky[-1] == "0 TRLR" and radky.index("0 @O1@ OBJE") < len(radky) - 1)

# celý export na ukázce
d = os.path.join(tempfile.mkdtemp(prefix="gedcom7_"), "projekt")
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "novy_projekt.py"), d, "--ukazka"],
                   capture_output=True, text=True, encoding="utf-8")
assert r.returncode == 0, r.stderr


def spust(*args):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(d, "tools", "ged_export.py"), *args],
                          cwd=d, capture_output=True, text=True, encoding="utf-8")


r = spust("--verze", "7")
zp = os.path.join(d, "pracovni", "rodokmen.zip")
ok("--verze 7: export proběhl", r.returncode == 0 and "GEDCOM 7.0" in r.stdout, r.stdout + r.stderr)
with zipfile.ZipFile(zp) as z:
    text = z.read("rodokmen.ged").decode("utf-8")
ok("--verze 7: soubor je GEDCOM 7.0", "\n2 VERS 7.0\n" in text and "CONC" not in text)
ged = os.path.join(d, "pracovni", "v7.ged")
open(ged, "w", encoding="utf-8").write(text)
recs = gi.read(ged)
ok("--verze 7: ged_import ho načte se všemi osobami",
   len([x for x in recs.values() if x["_type"] == "INDI"]) == text.count(" INDI\n"))
ok("--verze 7: návod pro MacFamilyTree", "MacFamilyTree" in r.stdout, r.stdout)
for volba in (["--slozka"], ["--rozdil", "data/osoby.py"]):
    r = spust("--verze", "7", *volba, "--prepsat")
    ok(f"--verze 7 s {volba[0]} odmítnuto", r.returncode != 0 and "5.5.1" in r.stderr, r.stdout + r.stderr)
r = spust("--verze", "6")
ok("--verze 6 odmítnuto", r.returncode != 0 and "--verze" in r.stderr, r.stderr)
r = spust("--verze", "5", "--bez-obrazku")
ok("--verze 5 = výchozí 5.5.1", r.returncode == 0
   and "2 VERS 5.5.1" in open(os.path.join(d, "pracovni", "rodokmen.ged"), encoding="utf-8").read(), r.stderr)
shutil.rmtree(os.path.dirname(d), ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
