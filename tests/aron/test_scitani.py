"""Testy aron_search.py scitani (sčítací operáty obce v ARONu). Bez internetu.

Z kořene repozitáře:  python3 -I tests/aron/test_scitani.py
Původ: tests/test_aron_search.py z vzoha/dejiny-domu-skill (eb7e19c, MIT), cesty upraveny; navíc víceřádkový popis
(Velká Čermná 1880, ARON 10. 12. 2026) a popis obce bez pomlčky („Velká Čermná čp. 1-48“).
"""
import contextlib, io, os, sys, tempfile, unittest
from unittest import mock

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared", "tools")
sys.path.insert(0, TOOLS)
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="aron_stav_")   # brzda nesmí sahat na stav skutečných dotazů
import aron_search  # noqa: E402

FOND = "Státní okresní archiv Ústí nad Orlicí: Okresní úřad Žamberk"
# zkrácené skutečné záznamy (upstream, 8. 12. 2026)
ZAZNAMY = {
    "1890": [{"id": "a1890", "name": f"{FOND}, 1890", "description": "Žamberk (Senftenberg) čp. 1-31"},
             {"id": "les", "name": "Archivní oddělení Zámrsk: Velkostatek Žamberk, inv. č.: 1, 1890",
              "description": "Rejstřík dřeva - polesí Žamberk"}],
    "1921": [{"id": "a1921", "name": f"{FOND}, 1921", "description": "Žamberk: obvod č. I, II"}],
}


def listview(path, telo, navic=0):
    rok = next(f["value"] for f in telo["filters"] if f["field"] == "name")
    items = ZAZNAMY.get(rok, [])
    return {"items": items[telo["offset"]:telo["offset"] + telo["size"]], "count": len(items) + navic}


def detail(apu_id):
    rok = apu_id.removeprefix("a")
    return {"parent": {"description": "Soudní okres Žamberk",
                       "parent": {"description": f"Sčítání lidu {rok}", "parent": {"description": "Sčítací operáty"}}},
            "digitalObjects": [{"files": [{"type": "TILE"}] * 3}]}


def vystup(funkce, *argumenty):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        funkce(*argumenty)
    return out.getvalue(), err.getvalue()


class ScitaniTest(unittest.TestCase):

    def test_dotaz_po_rocich_najde_i_1921_s_obvody(self):
        with mock.patch.object(aron_search, "post", side_effect=listview) as volani, \
             mock.patch.object(aron_search, "detail", side_effect=detail):
            out, err = vystup(aron_search.scitani, "Žamberk")
        self.assertEqual(volani.call_count, len(aron_search.ROKY_SCITANI))   # jeden dotaz na rok, ne celá obec
        self.assertIn("a1890 | 1890 |", out)
        self.assertIn("a1921 | 1921 |", out)
        self.assertIn("Žamberk: obvod č. I, II | snímků 3", out)
        self.assertNotIn("polesí", out)
        self.assertEqual(err, "")

    def test_neuplny_rok_hlasi_varovani(self):
        def plny(path, telo):   # ARON hlásí víc záznamů, než vrátil (strop)
            return listview(path, telo, navic=1)
        with mock.patch.object(aron_search, "post", side_effect=plny), \
             mock.patch.object(aron_search, "detail", side_effect=detail):
            out, err = vystup(aron_search.scitani, "Žamberk")
        self.assertIn("výpis není úplný", err)
        self.assertIn("1890 (2 z 3)", err)

    def test_nic_nenalezeno(self):
        with mock.patch.object(aron_search, "post", return_value={"items": [], "count": 0}), \
             mock.patch.object(aron_search, "detail", side_effect=AssertionError("detail se nemá volat")):
            out, _ = vystup(aron_search.scitani, "Nikde")
        self.assertIn("nenalezeno", out)


class TvarPopisuTest(unittest.TestCase):

    def test_obec_bez_pomlcky_pred_cislem(self):
        self.assertTrue(aron_search.je_obec("Velká Čermná čp. 1-48", "Velká Čermná"))
        self.assertTrue(aron_search.je_obec("Žamberk (Senftenberg) čp. 1-31", "Žamberk"))
        self.assertTrue(aron_search.je_obec("Žamberk: obvod č. I", "Žamberk"))
        self.assertFalse(aron_search.je_obec("Žamberkov", "Žamberk"))
        self.assertFalse(aron_search.je_obec("Rejstřík dřeva - polesí Žamberk", "Žamberk"))

    def test_viceradkovy_popis_na_jednom_radku(self):
        i = {"id": "c13", "name": "Státní okresní archiv Rychnov nad Kněžnou: Okresní úřad Rychnov nad Kněžnou I, 1880",
             "description": "Velká Čermná čp. 1 - 52\nzbořeno čp. 6\nspáleniště čp.: 16, 20\n"}
        rok, popis, radek = aron_search.radek_scitani(i, detail("a1880"))
        self.assertEqual(rok, "1880")
        self.assertNotIn("\n", radek)
        self.assertIn("Velká Čermná čp. 1 - 52; zbořeno čp. 6; spáleniště čp.: 16, 20 | snímků 3", radek)

    def test_zaznam_mimo_scitani_vynechan(self):
        i = {"id": "x", "name": "Fond X, 1890", "description": "Žamberk"}
        self.assertIsNone(aron_search.radek_scitani(i, {"parent": {"description": "Pozemkové knihy"}}))


if __name__ == "__main__":
    unittest.main()
