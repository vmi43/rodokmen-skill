"""Testy kniha.py (Knihovny.cz a obsah v DNB): dotaz a výpis záznamu. Bez internetu.

Z kořene repozitáře:  python3 -I tests/podminky/test_kniha.py
Původ: tests/test_kniha.py z vzoha/dejiny-domu-skill (commit eb7e19c), cesty upraveny, přidán limit v slusne.py.
"""
import os, sys, tempfile, unittest, urllib.parse

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared", "tools")
sys.path.insert(0, TOOLS)
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="kniha_stav_")   # brzda nesmí sahat na stav skutečných dotazů
import kniha  # noqa: E402
import slusne  # noqa: E402

# zkrácený skutečný záznam API Knihovny.cz (6. 12. 2026)
ZAZNAM = {"id": "vkol.SVK01-001373446",
          "title": "Rund um den Turmberg : Chronik Pfarrgemeinde Malsching im Böhmerwald",
          "authors": {"primary": {"Franz Irsigler, 1941-": []}, "secondary": [], "corporate": []},
          "publicationDates": ["[1988?]"], "placesOfPublication": ["[Eichstätt] :"],
          "dedupIds": ["vkol.SVK01-001373446", "caslin.SKC01-1", "vkol.SVK01-2", "mzk.MZK01-3"]}


class KnihaTest(unittest.TestCase):

    def test_dotaz_hleda_v_nazvu(self):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(kniha.knihovny_dotaz("Rund um den Turmberg")).query)
        self.assertEqual(q["lookfor"], ["Rund um den Turmberg"])
        self.assertEqual(q["type"], ["Title"])
        self.assertIn("dedupIds", q["field[]"])

    def test_knihovny_bez_souborneho_katalogu_a_duplicit(self):
        self.assertEqual(kniha.knihovny_zaznamu(ZAZNAM), ["vkol", "mzk"])

    def test_radek(self):
        self.assertEqual(kniha.radek_knihovny(ZAZNAM),
                         "[1988?] | Rund um den Turmberg : Chronik Pfarrgemeinde Malsching im Böhmerwald | "
                         "Franz Irsigler, 1941- | [Eichstätt] | knihovny: vkol, mzk | "
                         "https://www.knihovny.cz/Record/vkol.SVK01-001373446")

    def test_jen_soubornny_katalog(self):
        z = dict(ZAZNAM, id="caslin.SKC01-1", dedupIds=["caslin.SKC01-1"], authors={"primary": []})
        self.assertIn("jen Souborný katalog ČR", kniha.radek_knihovny(z))

    def test_dnb_dotaz_s_autorem(self):
        self.assertEqual(kniha.dnb_dotaz("Turmberg", "Irsigler"), 'tit="Turmberg" and per="Irsigler"')

    def test_knihovny_cz_30_s_podle_robots(self):
        self.assertEqual(slusne.LIMITY.get("knihovny.cz"), (30.0, 30.0))


if __name__ == "__main__":
    unittest.main()
