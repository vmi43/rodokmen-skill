#!/usr/bin/env python3
"""Testy shared/tools/soal_zoomify.py: úrovně Zoomify a zmenšení na úroveň, bez sítě.

Z kořene repozitáře:
  python3 -I tests/zoomify/test_soal_zoomify.py [složka s nástroji, výchozí shared/tools]
Převzato z upstreamu vzoha/dejiny-domu-skill (9325e8b, tests/test_soal_zoomify.py), přepsáno na styl našich testů.
"""
import importlib.util, os, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(REPO, "shared", "tools")
os.environ.setdefault("SLUSNE_STAV", tempfile.mkdtemp(prefix="zoomify_slusne_"))   # brzda nesahá na skutečný stav
sys.path.insert(0, TOOLS)
spec = importlib.util.spec_from_file_location("soal_zoomify", os.path.join(TOOLS, "soal_zoomify.py"))
sz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sz)

vysledky = []


def ok(nazev, podminka, detail=""):
    vysledky.append(bool(podminka))
    print(("OK   " if podminka else "CHYBA"), nazev, "" if podminka else detail)


def zkus(nazev, f, ocekavane):
    try:
        v = f()
    except Exception as e:   # starý nástroj funkce nemá: test má selhat, ne spadnout
        v = f"{type(e).__name__}: {e}"
    ok(nazev, v == ocekavane, f"{v!r} ≠ {ocekavane!r}")


# dvojstrana matriky 4542 × 2128 px, dlaždice 256: nejmenší úroveň je jedna dlaždice 142 × 67
dims = (lambda: sz.urovne(4542, 2128, 256))
zkus("nejmenší úroveň je jedna dlaždice", lambda: dims()[0], (142, 67))
zkus("největší úroveň je plné rozlišení", lambda: dims()[-1], (4542, 2128))
zkus("zmenšení 3 = osmina", lambda: dims()[sz.uroven(dims(), 3)], (568, 266))
zkus("zmenšení 0 = plné rozlišení (6 úrovní, index 5)", lambda: sz.uroven(dims(), 0), 5)
zkus("zmenšení 5 (= počet úrovní − 1) = nejmenší náhled", lambda: sz.uroven(dims(), 5), 0)
zkus("zmenšení 9 (víc, než kniha má) = nejmenší náhled, ne záporný index", lambda: sz.uroven(dims(), 9), 0)
zkus("snímek menší než dlaždice má jedinou úroveň", lambda: sz.urovne(200, 100, 256), [(200, 100)])

print(f"\n{sum(vysledky)} z {len(vysledky)} testů prošlo")
sys.exit(0 if all(vysledky) else 1)
