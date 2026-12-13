"""Testy sdileni.py (jen čtení z Mapy matrik a indexu matrik) bez sítě: knihy z adres, odhad snímku, výpis najdi a kniha.
Z kořene repozitáře:  python3 -I tests/podminky/test_sdileni.py
Původ: tests/test_sdileni.py z vzoha/dejiny-domu-skill (commit 5c1715b), zúženo na čtení; navíc kontrola, že nástroj nic neodesílá."""
import contextlib, io, os, sys, tempfile, unittest

os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="sdileni_stav_")   # brzda nesmí sahat na stav skutečných dotazů
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared", "tools")
sys.path.insert(0, TOOLS)
import sdileni  # noqa: E402

PF = "https://www.portafontium.eu/register/soap-pn/kozlany-22"
OBEC = [{"signature": "Kožlany 22", "archive": "soa-plzen", "portal_id": "kozlany-22", "records": {"Z": "1900–1930"},
         "order": "chronological", "points": 2, "path": "svazky/soa-plzen/kozlany-22.json"}]
SVAZEK = {"signature": "Kožlany 22", "order": "chronological", "url": PF, "notes": ["od sn. 60 jiné stránkování"],
          "points": [{"scan": 10, "year": 1900}, {"scan": 30, "year": 1910}]}
KNIHY = [{"id": "portafontium/kozlany-22", "precteno": 5}]


def falesna_sit(url, *a, **k):
    if url.endswith("/obce/kozlany.json"):
        return OBEC
    if url.endswith("/svazky/soa-plzen/kozlany-22.json"):
        return SVAZEK
    if url.endswith("/data/knihy.json"):
        return KNIHY
    return None


class SdileniTest(unittest.TestCase):

    def test_kniha_z_url(self):
        self.assertEqual(sdileni.kniha_z_url(PF), ("soa-plzen", "portafontium", "kozlany-22"))
        self.assertEqual(sdileni.kniha_z_url("https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/4888"),
                         ("soa-praha", "soapraha", "4888"))
        self.assertEqual(sdileni.kniha_z_url("https://ebadatelna.soapraha.cz/d/11973/15")[2], "11973")
        self.assertEqual(sdileni.kniha_z_url("https://katalog.ahmp.cz/pragapublica/permalink?xid=144286C6CCB648968F0C7879316827D0"),
                         ("ahmp", "ahmp", "144286C6CCB648968F0C7879316827D0"))
        self.assertEqual(sdileni.kniha_indexu(("ahmp", "ahmp", "144286C6CCB648968F0C7879316827D0")), "144286c6")   # index: 8 znaků
        self.assertIsNone(sdileni.kniha_z_url("https://aron.vychodoceskearchivy.cz/apu/abc"))
        self.assertIsNone(sdileni.kniha_z_url("https://www.mza.cz/actapublica/"))

    def test_kniha_z_url_dalsi_archivy(self):   # z eb7e19c: archivy, které mapa přijímá; index matrik je zatím nemá
        for url, cekam in [
            ("https://digi.ceskearchivy.cz/127297", ("soa-trebon", None, "127297")),
            ("https://digi.ceskearchivy.cz/DA?lang=cs&id=123456&page=65", ("soa-trebon", None, "123456")),
            ("https://www.mza.cz/actapublica/matrika/detail/3877", ("mza-brno", None, "3877")),
            ("https://digi.archives.cz/da/permalink?xid=30C10FB1ABF54A70AC9B3E54E52E3FD9", ("za-opava", None, "30c10fb1-abf5-4a70-ac9b-3e54e52e3fd9")),
            ("https://digi.archives.cz/da/permalink?xid=be930f8c-f13c-102f-8255-0050568c0263",   # mapa má xid s pomlčkami
             ("za-opava", None, "be930f8c-f13c-102f-8255-0050568c0263")),
            ("https://digi.soalitomerice.cz/da/permalink?xid=6e4224c5253a499fa16337279f1a0daf", ("soa-litomerice", None, "6e4224c5-253a-499f-a163-37279f1a0daf")),
            ("https://aron.vychodoceskearchivy.cz/apu/1b2c3d4e-0000-4a5b-8c9d-0123456789ab",
             ("soa-zamrsk", None, "1b2c3d4e-0000-4a5b-8c9d-0123456789ab")),
            ("https://katalog.ahmp.cz/pragapublica/permalink?xid=168D806EE15440A2BA47401D7F3EAA53&scan=1", ("ahmp", "ahmp", "168D806EE15440A2BA47401D7F3EAA53")),
            ("https://digi.ahmp.cz/pragapublica/permalink/168D806EE15440A2BA47401D7F3EAA53/ebb6aac847754e21b6d49b68b20ee5f7",
             ("ahmp", "ahmp", "168D806EE15440A2BA47401D7F3EAA53")),
        ]:
            self.assertEqual(sdileni.kniha_z_url(url), cekam, url)

    def test_kniha_z_archivu_bez_indexu(self):   # mapa Zámrsk zná, index ne: řekne to a do indexu se neptá
        dotazy, puvodni = [], sdileni.json_z
        sdileni.json_z = lambda url, *a, **k: dotazy.append(url)
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(sdileni.kniha("https://aron.vychodoceskearchivy.cz/apu/1b2c3d4e-0000-4a5b-8c9d-0123456789ab"), 0)
        finally:
            sdileni.json_z = puvodni
        self.assertIn("Index matrik tenhle archiv zatím nemá.", out.getvalue())
        self.assertEqual(dotazy, [f"{sdileni.MAPA}/svazky/soa-zamrsk/1b2c3d4e-0000-4a5b-8c9d-0123456789ab.json"])

    def test_odhad(self):
        body = [{"scan": 10, "year": 1800}, {"scan": 30, "year": 1810}, {"scan": 40, "year": 1812, "year_to": 1813}]
        self.assertEqual(sdileni.odhad(body, 1805), (20, "odhad mezi sn. 10 (1800) a 30 (1810)"))
        self.assertEqual(sdileni.odhad(body, 1813)[0], 40)
        self.assertIsNone(sdileni.odhad(body, 1700))
        self.assertEqual(sdileni.slug("Nová Ves u Plzně"), "nova-ves-u-plzne")

    def test_najdi_vypise_odhad_a_poznamky(self):
        puvodni = sdileni.json_z
        sdileni.json_z = falesna_sit
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(sdileni.najdi("Kožlany", 1905, "Z"), 0)
        finally:
            sdileni.json_z = puvodni
        text = out.getvalue()
        self.assertIn("Kožlany 22", text)
        self.assertIn("začni na sn. 20", text)
        self.assertIn("od sn. 60 jiné stránkování", text)

    def test_najdi_neznama_obec_nepada(self):
        puvodni = sdileni.json_z
        sdileni.json_z = lambda url, *a, **k: None
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(sdileni.najdi("Nikde"), 0)
        finally:
            sdileni.json_z = puvodni
        self.assertIn("nezná", out.getvalue())

    def test_prerusene_cteni_nepada(self):
        import http.client
        stara_cache, stary_open = sdileni.CACHE, sdileni.urllib.request.urlopen
        sdileni.CACHE = tempfile.mkdtemp(prefix="sdileni_cache_")

        def pad(*a, **k):
            raise http.client.IncompleteRead(b"x")
        sdileni.urllib.request.urlopen = pad
        try:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertIsNone(sdileni.stahni("https://pe-pan.github.io/matriky-index/data/knihy.json"))
        finally:
            sdileni.CACHE, sdileni.urllib.request.urlopen = stara_cache, stary_open
        self.assertIn("neodpovídá", err.getvalue())

    def test_nepsatelna_mezipamet_nepada(self):
        import io as _io
        stara = (sdileni.CACHE, sdileni.urllib.request.urlopen, sdileni.brzda)
        soubor = tempfile.NamedTemporaryFile(prefix="sdileni_cache_")
        sdileni.CACHE = os.path.join(soubor.name, "podadresar")   # pod souborem nejde složku založit

        class Odpoved(_io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False
        sdileni.urllib.request.urlopen = lambda *a, **k: Odpoved("ok".encode())
        sdileni.brzda = lambda url: None
        try:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(sdileni.stahni("https://pe-pan.github.io/matriky-index/data/knihy.json"), "ok")
        finally:
            sdileni.CACHE, sdileni.urllib.request.urlopen, sdileni.brzda = stara
            soubor.close()
        self.assertIn("bez ní", err.getvalue())

    def test_nic_se_neodesila(self):
        for jmeno in ("odeslat", "bod", "souhlas", "navrh", "gh", "odeslat_schrankou"):
            self.assertFalse(hasattr(sdileni, jmeno), jmeno)
        self.assertEqual(sdileni.main(["odeslat"]), 2)
        with open(os.path.join(TOOLS, "sdileni.py"), encoding="utf-8") as f:
            self.assertNotIn("subprocess", f.read())


if __name__ == "__main__":
    unittest.main()
