"""Test úředních (gruntovních) knih v portafontium.py – offline na uloženém výřezu stránky knihy.

Z kořene repozitáře:
  python3 -I tests/portafontium/test_amtsbuch.py shared/tools
Převzato z sarsonj/rodokmen-skill 0.12.3 (9d3ef0d), upraveno pro zápis přes zapis.py a stránky sčítání.
Na archiv nechodí: get() se nahradí uloženou stránkou (amtsbuch_kolinec_k05.html, stav 9. 12. 2026).
"""
import contextlib, io, json, os, shutil, sys, tempfile

TOOLS = os.path.abspath(sys.argv[1])
TU = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()   # dočasný projekt: „svazek“ zapisuje přes zapis.py, který běží jen v projektu (data/STAV.md)
shutil.copytree(TOOLS, os.path.join(tmp, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
os.makedirs(os.path.join(tmp, "data"))
with open(os.path.join(tmp, "data", "STAV.md"), "w", encoding="utf-8") as f:
    f.write("# Stav\n")
sys.path.insert(0, os.path.join(tmp, "tools"))
sys.argv = sys.argv[:1] + ["x"]   # portafontium.py bez argumentů vypíše nápovědu a skončí
import portafontium as pf  # noqa: E402

vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:600]}", flush=True)


ADRESY = []


def fake_get(url, binary=False):
    ADRESY.append(url)
    if url == "/amtsbuch/soap-kt/am-kolinec/k05":
        return open(os.path.join(TU, "amtsbuch_kolinec_k05.html"), encoding="utf-8").read()
    return "<html></html>"


pf.get = fake_get

# adresa: úřední kniha i matrika, krátký tvar i celá adresa
for vstup, cekam in [
    ("soap-kt/am-kolinec/k05", ("soap-kt/am-kolinec/k05", "/amtsbuch/soap-kt/am-kolinec/k05")),
    ("https://www.portafontium.eu/amtsbuch/soap-kt/am-kolinec/k05?page=1",
     ("soap-kt/am-kolinec/k05", "/amtsbuch/soap-kt/am-kolinec/k05")),
    ("dolni-bela-17", ("dolni-bela-17", "/register/soap-pn/dolni-bela-17")),
    ("https://www.portafontium.eu/register/soap-pn/dolni-bela-17", ("dolni-bela-17", "/register/soap-pn/dolni-bela-17")),
    ("portafontium.eu/register/soap-pn/dolni-bela-17", ("dolni-bela-17", "/register/soap-pn/dolni-bela-17")),
    ("register/soap-pn/dolni-bela-17", ("dolni-bela-17", "/register/soap-pn/dolni-bela-17")),
    # dům ze sčítání lidu nesmí spadnout mezi úřední knihy
    ("34427062", ("34427062", "/iipimage/34427062")),
    ("portafontium.eu/iipimage/34427062", ("34427062", "/iipimage/34427062")),
]:
    check(f"adresa {vstup}", pf.adresa(vstup) == cekam, pf.adresa(vstup))

try:
    pf.adresa("https://www.portafontium.eu/amtsbuch/soap-kt/am-kolinec")
    check("neúplná adresa úřední knihy skončí chybou", False)
except SystemExit as e:
    check("neúplná adresa úřední knihy skončí chybou", "musí končit" in str(e), e)

kniha, fields, scans, links = pf.info("https://www.portafontium.eu/amtsbuch/soap-kt/am-kolinec/k05")
check("info: typ knihy", fields.get("Typ knihy") == "pozemková kniha", fields)
check("info: datace", fields.get("Datace") == "1779–1816", fields.get("Datace"))
check("info: 5 snímků", len(scans) == 5, scans)
check("info: mezipaměť pod jménem bez lomítek",
      os.path.exists(os.path.join(pf.CACHE, "soap-kt_am-kolinec_k05.html")), os.listdir(pf.CACHE))

_, _, path, link = pf.scan("soap-kt/am-kolinec/k05", "2")
check("snímek 2: cesta IIIF", path.endswith("am-kolinec_k05_0020.jp2"), path)
check("snímek 2: odkaz ke stejnému snímku", link.endswith("am-kolinec_k05_0020"), link)

with contextlib.redirect_stdout(io.StringIO()):
    pf.svazek("soap-kt/am-kolinec/k05")
d = json.load(open(os.path.join(tmp, "data", "svazky.json"), encoding="utf-8"))
z = d.get("pf_soap-kt_am-kolinec_k05", {})
check("svazek: klíč a archiv s fondem", z.get("archiv", "").startswith("Klatovy") and "Kolinec" in z.get("archiv", ""), z)
check("svazek: signatura a typ", z.get("svazek") == "K 5, pozemková kniha", z.get("svazek"))
check("svazek: adresa knihy", z.get("url") == "https://www.portafontium.eu/amtsbuch/soap-kt/am-kolinec/k05", z.get("url"))
check("stránka knihy stažena jen jednou", ADRESY.count("/amtsbuch/soap-kt/am-kolinec/k05") == 1, ADRESY)

shutil.rmtree(tmp, ignore_errors=True)
print(f"{sum(vysledky)} z {len(vysledky)} správně")
sys.exit(0 if all(vysledky) else 1)
