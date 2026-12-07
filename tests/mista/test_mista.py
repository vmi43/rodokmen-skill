#!/usr/bin/env python3
"""Testy shared/tools/mista.py: ruční souřadnice (`pridej … --souradnice`) a nedostupný geokodér Mapy.com.

Z kořene repozitáře:
  python3 -I tests/mista/test_mista.py
Nic nestahuje: urlopen se nahradí, projekt je v dočasné složce. Myšlenka převzata z upstreamu 0.10.1
(tests/mista/test_mista.py tam testuje Nominatim, my geokódujeme přes Mapy.com).
"""
import contextlib, importlib.util, io, json, os, sys, tempfile, urllib.error

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SLUSNE_STAV", tempfile.mkdtemp(prefix="mista_slusne_"))   # brzda nesahá na skutečný stav
os.environ["MAPY_API_KEY"] = "test"
spec = importlib.util.spec_from_file_location("mista", os.path.join(REPO, "shared", "tools", "mista.py"))
mista = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mista)
mista.time.sleep = lambda s: None   # opakovaný pokus bez čekání

vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


def spust(cache, argv, urlopen):
    """main() v dočasném projektu; vrátí (kód ukončení nebo None, výstup, mista.json, počet dotazů)."""
    root = tempfile.mkdtemp(prefix="mista_")
    os.makedirs(os.path.join(root, "data"))
    open(os.path.join(root, "data", "osoby.py"), "w", encoding="utf-8").write("P = {}\n")
    out = os.path.join(root, "data", "mista.json")
    json.dump(cache, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    dotazy = []

    def falesny(req, timeout=None):
        dotazy.append(req.full_url)
        return urlopen(req)

    puvodni = mista.ROOT, mista.OUT, mista.urllib.request.urlopen, sys.argv
    mista.ROOT, mista.OUT, mista.urllib.request.urlopen, sys.argv = root, out, falesny, ["mista.py"] + argv
    vystup, kod = io.StringIO(), None
    try:
        with contextlib.redirect_stdout(vystup):
            mista.main()
    except SystemExit as e:
        kod = e.code
    finally:
        mista.ROOT, mista.OUT, mista.urllib.request.urlopen, sys.argv = puvodni
    return kod, vystup.getvalue(), json.load(open(out, encoding="utf-8")), len(dotazy)


def nesmi_volat(req):
    raise AssertionError("geokodér se neměl volat")


def chyba(kod):
    def f(req):
        raise urllib.error.HTTPError(req.full_url, kod, "chyba", {}, None)
    return f


# pridej --souradnice: bod se uloží jako ruční, geokodér se nevolá
kod, out, c, n = spust({}, ["pridej", "Samota", "--souradnice", "49.6512, 15.2031"], nesmi_volat)
e = c.get("Samota", {})
ok("--souradnice: uloží bod", (e.get("lat"), e.get("lon")) == (49.6512, 15.2031), c)
ok("--souradnice: ruční bod (znovu ho nepřepíše)", e.get("rucne") is True and n == 0, (e, n))
ok("--souradnice: bez chyby", kod in (None, 0), kod)

kod, out, c, n = spust({}, ["--souradnice", "49.6,15.2"], nesmi_volat)
ok("--souradnice bez pridej: odmítne", isinstance(kod, str) and "pridej" in kod, kod)
kod, out, c, n = spust({}, ["pridej", "Samota", "--souradnice", "149.6,15.2"], nesmi_volat)
ok("--souradnice mimo rozsah: odmítne", isinstance(kod, str) and "desetinných" in kod and "Samota" not in c, kod)
kod, out, c, n = spust({}, ["pridej", "Samota", "--souradnice"], nesmi_volat)
ok("--souradnice bez hodnoty: odmítne", isinstance(kod, str) and "desetinných" in kod, kod)

# geokodér nedostupný: hotová místa zůstanou, jedna srozumitelná věta, 5xx jednou zopakuje
hotove = {"Lhota": {"re": "Lhot", "lat": 50.0, "lon": 15.0, "mapy": "Lhota"}, "Dub": {"re": "Dub", "dotaz": "Dub"}}
kod, out, c, n = spust(hotove, [], chyba(503))
ok("503: srozumitelná hláška", isinstance(kod, str) and "neodpovídá" in kod and "HTTP 503" in kod, kod)
ok("503: hotové místo zůstalo uložené", c.get("Lhota", {}).get("lat") == 50.0, c)
ok("503: jeden opakovaný pokus", n == 2, n)
kod, out, c, n = spust(hotove, [], chyba(429))
ok("429: znovu nezkouší", isinstance(kod, str) and "HTTP 429" in kod and n == 1, (kod, n))
try:
    spust(hotove, [], chyba(403))
    ok("403 (špatný klíč): chyba nezmizí v hlášce o nedostupnosti", False)
except urllib.error.HTTPError as e:
    ok("403 (špatný klíč): chyba nezmizí v hlášce o nedostupnosti", e.code == 403)

print(f"\n{sum(vysledky)} z {len(vysledky)} testů prošlo")
sys.exit(0 if all(vysledky) else 1)
