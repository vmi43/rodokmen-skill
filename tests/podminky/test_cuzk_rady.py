"""Test výkazu ploch (`listy`), řad S-1952 a ZM 10 (`rady`) a odkazu na list (`export`) v cuzk_archiv.py. Bez internetu.

Z kořene repozitáře:  python3 -I tests/podminky/test_cuzk_rady.py
Původ: nový test k převzetí z vzoha/dejiny-domu-skill (commit eb7e19c), dotazy na Archiv ČÚZK nahrazené podvrhem.
"""
import contextlib, io, os, shutil, sys, tempfile, unittest

SHARED = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared")
# nástroj odmítne běžet mimo složku projektu (data/STAV.md), proto ho zkopírujeme do dočasného projektu
PROJEKT = tempfile.mkdtemp(prefix="cuzk_rady_")
shutil.copytree(os.path.join(SHARED, "tools"), os.path.join(PROJEKT, "tools"))
os.makedirs(os.path.join(PROJEKT, "data"))
open(os.path.join(PROJEKT, "data", "STAV.md"), "w").close()
sys.path.insert(0, os.path.join(PROJEKT, "tools"))
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="cuzk_rady_stav_")   # brzda nesmí sahat na stav skutečných dotazů
import cuzk_archiv  # noqa: E402

ARCHIV = "https://ags.cuzk.gov.cz/archiv/"


class Podvrh:
    """Nahradí dotazy na server (klady, archiv, místo) pevnými odpověďmi a zapamatuje si hledané rastry."""

    def __init__(self, klady=None, rastry=None):
        self.klady, self.rastry, self.hledano = klady or [], rastry or {}, []

    def __enter__(self):
        self.puvodni = cuzk_archiv.klady, cuzk_archiv.archiv, cuzk_archiv.mista.stred, cuzk_archiv.save_jpeg
        cuzk_archiv.klady = lambda *a: {"results": self.klady}
        cuzk_archiv.archiv = self.archiv
        cuzk_archiv.mista.stred = lambda m: (50.0, 14.0)
        cuzk_archiv.save_jpeg = lambda img, out: None
        return self

    def __exit__(self, *a):
        cuzk_archiv.klady, cuzk_archiv.archiv, cuzk_archiv.mista.stred, cuzk_archiv.save_jpeg = self.puvodni

    def archiv(self, cesta, params, binary=False):
        if binary:
            return b"\xff\xd8obrazek"
        if "where" in params:
            vzor = params["where"].split("'")[1].strip("%")
            self.hledano.append(vzor)
            return {"features": [{"attributes": {"OBJECTID": 7, "Name": n}} for n in self.rastry.get(vzor, [])]}
        return {"features": [{"attributes": {"OBJECTID": 7, "Name": self.rastry["export"]},
                              "geometry": {"rings": [[[0, 0], [100, 0], [100, 50], [0, 50]]]}}]}


def vystup(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*a)
    return buf.getvalue()


class OdkazListuTest(unittest.TestCase):

    def test_originalni_mapa(self):
        self.assertEqual(cuzk_archiv.odkaz_listu("B2_a_4C_518_01"),
                         ARCHIV + "openmap.html?typ=orm&idrastru=B2_a_4C_518_01")

    def test_s1952_a_zm(self):
        self.assertIn("typ=topo1952&", cuzk_archiv.odkaz_listu("D7_2__M-33-114-C-a-2"))
        self.assertIn("typ=zm&", cuzk_archiv.odkaz_listu("D8_1_1_32-24-05_2018_"))

    def test_neovereny_typ_vede_na_archiv(self):
        self.assertEqual(cuzk_archiv.odkaz_listu("BUD286018270"), ARCHIV)   # indikační skica

    def test_nazev_v_odkazu_je_zakodovany(self):
        self.assertTrue(cuzk_archiv.odkaz_listu("B2_a_4C_5 18&x").endswith("idrastru=B2_a_4C_5%2018%26x"))

    def test_export_vypise_odkaz(self):
        with Podvrh(rastry={"export": "B2_a_6C_518_02"}):
            text = vystup(cuzk_archiv.export, "stable", "7", os.path.join(PROJEKT, "list.jpg"), "0,0,1,1", 600)
        self.assertIn("url do mapy.json): " + ARCHIV + "openmap.html?typ=cioc&idrastru=B2_a_6C_518_02", text)


class VykazPlochTest(unittest.TestCase):

    def klad(self, **navic):
        return [{"attributes": dict({"NAZ_PUV_CS": "Lniště", "om_SIGN_INV": "B2_a_4C_518", "S0X": "c|BUD286"}, **navic)}]

    def test_vykaz_ploch_se_vypise(self):
        with Podvrh(klady=self.klad(vp_SIGN_NOMEN="B2_d_1_123")):
            text = vystup(cuzk_archiv.listy, "Lniště 1")
        self.assertIn("výkaz ploch", text)
        self.assertIn('rastry nonstable "B2_d_1_123"', text)

    def test_skica_pomlcka_neni_v_kladu(self):
        for hodnota in ("-", "c|-", None):
            with self.subTest(S0X=hodnota), Podvrh(klady=self.klad(S0X=hodnota)):
                text = vystup(cuzk_archiv.listy, "Lniště 1")
            self.assertIn("indikační skica: není v kladu", text)
            self.assertNotIn('rastry skici', text)

    def test_skica_se_vypise(self):
        with Podvrh(klady=self.klad()):
            self.assertIn('rastry skici "BUD286"', vystup(cuzk_archiv.listy, "Lniště 1"))

    def test_bez_vykazu_nic(self):
        with Podvrh(klady=self.klad()):
            self.assertNotIn("výkaz ploch", vystup(cuzk_archiv.listy, "Lniště 1"))


class RadyTest(unittest.TestCase):

    def rady(self, *klady, rastry=None):
        with Podvrh(klady=list(klady), rastry=rastry) as p:
            return vystup(cuzk_archiv.rady, "Lniště 1"), p.hledano

    def test_s1952_podrobne_meritko_hleda_rastr(self):
        text, hledano = self.rady({"layerId": 4, "layerName": "topo", "attributes": {
            "SIGN_NOMEN": "D7_2__M-33-114-C-a-2", "MERITKO": "1 : 10 000"}},
            rastry={"D7_2__M-33-114-C-a-2": ["D7_2__M-33-114-C-a-2"]})
        self.assertEqual(hledano, ["D7_2__M-33-114-C-a-2"])
        self.assertIn("topografická mapa S-1952", text)
        self.assertIn("export nonstable 7 D7_2__M-33-114-C-a-2", text)

    def test_s1952_male_meritko_jen_jmenuje(self):
        text, hledano = self.rady({"layerId": 4, "layerName": "topo", "attributes": {
            "SIGN_NOMEN": "D7_5__M-33-114", "MERITKO": "1 : 50 000", "NAZEV_JEDNOTKY": "Topografická mapa 1 : 50 000"}})
        self.assertEqual(hledano, [])
        self.assertIn("menší měřítka (dům na nich není vidět, jen v aplikaci): Topografická mapa 1 : 50 000", text)

    def test_zm10_hleda_rastr(self):
        _, hledano = self.rady({"layerId": 15, "layerName": "zm", "attributes": {
            "SIGNATURA": "D8_1_1", "SKENY": "32-24-05", "VRSTVA": "ZM10"}})
        self.assertEqual(hledano, ["D8_1_1_32-24-05_"])

    def test_zm25_jen_jmenuje(self):
        text, hledano = self.rady({"layerId": 15, "layerName": "archiv_nespojene_zm_klady", "attributes": {
            "SIGNATURA": "D8_2", "SKENY": "32-24", "VRSTVA": "ZM25"}})
        self.assertEqual(hledano, [])
        self.assertIn("archiv_nespojene_zm_klady", text)

    def test_s1952_bez_skenu(self):
        text, _ = self.rady({"layerId": 4, "layerName": "topo", "attributes": {"MERITKO": "1 : 5000"}})
        self.assertIn("list není naskenovaný", text)


try:
    from PIL import Image
except ImportError:
    Image = None


def jpeg(jas):
    buf = io.BytesIO()
    Image.new("L", (100, 100), jas).save(buf, "JPEG")
    return buf.getvalue()


def snimek(oid, jmeno, x0, y0, sirka=1000):
    return {"attributes": {"OBJECTID": oid, "Name": jmeno},
            "geometry": {"rings": [[[x0, y0], [x0 + sirka, y0], [x0 + sirka, y0 + sirka], [x0, y0 + sirka]]]}}


class LmsNahledTest(unittest.TestCase):

    def test_od_stredu(self):
        self.assertEqual(cuzk_archiv.od_stredu(snimek(1, "a", 0, 0)["geometry"], 500, 500), 0)
        self.assertAlmostEqual(cuzk_archiv.od_stredu(snimek(1, "a", 0, 0)["geometry"], 1000, 500), .5)

    @unittest.skipIf(Image is None, "bez Pillow nejde obrázek vyrobit")
    def test_okraj_filmu_preskoci_a_vezme_dalsi_snimek(self):
        stred, okraj = snimek(1, "W.1949.A.1", -500, -500), snimek(2, "W.1949.A.2", -900, -900)
        stazeno, ulozeno = [], []
        obrazky = {1: jpeg(5), 2: jpeg(140)}   # snímek nejblíž středu je černý okraj filmu

        def archiv(cesta, params, binary=False):
            oid = __import__("json").loads(params["mosaicRule"])["lockRasterIds"][0]
            stazeno.append(oid)
            return obrazky[oid]
        puvodni = cuzk_archiv.archiv, cuzk_archiv.save_jpeg
        cuzk_archiv.archiv, cuzk_archiv.save_jpeg = archiv, lambda img, out: ulozeno.append(os.path.basename(out))
        try:
            text = vystup(cuzk_archiv.lms_nahled, {"1949": [okraj, stred]}, 0, 0, os.path.join(PROJEKT, "pracovni", "lms"))
        finally:
            cuzk_archiv.archiv, cuzk_archiv.save_jpeg = puvodni
        self.assertEqual(stazeno, [1, 2])
        self.assertEqual(ulozeno, ["lms_1949_W.1949.A.2.jpg"])
        self.assertIn("do PDF ani na web ne", text)

    @unittest.skipIf(Image is None, "bez Pillow nejde obrázek vyrobit")
    def test_jen_okraj_filmu_nic_neulozi(self):
        puvodni = cuzk_archiv.archiv, cuzk_archiv.save_jpeg
        ulozeno = []
        cuzk_archiv.archiv = lambda *a, **k: jpeg(5)
        cuzk_archiv.save_jpeg = lambda img, out: ulozeno.append(out)
        try:
            text = vystup(cuzk_archiv.lms_nahled, {"1952": [snimek(1, "W.1952.A.1", 0, 0)]}, 0, 0,
                          os.path.join(PROJEKT, "pracovni", "lms"))
        finally:
            cuzk_archiv.archiv, cuzk_archiv.save_jpeg = puvodni
        self.assertEqual(ulozeno, [])
        self.assertIn("1952: místo jen na okraji filmu", text)

    def test_bez_nahledu_nic_nestahuje(self):
        volano = []
        puvodni = cuzk_archiv.archiv, cuzk_archiv.mista.stred, cuzk_archiv.mista.sjtsk, cuzk_archiv.lms_nahled
        cuzk_archiv.archiv = lambda cesta, params, binary=False: (volano.append((cesta, params["returnGeometry"])) or
                                                                  {"features": [snimek(1, "W.1949.A.1", 0, 0)]})
        cuzk_archiv.mista.stred = lambda m: (50.0, 14.0)
        cuzk_archiv.mista.sjtsk = lambda lat, lon: (500, 500)
        cuzk_archiv.lms_nahled = lambda *a: volano.append("nahled")
        try:
            text = vystup(cuzk_archiv.lms, "Lniště 1")
            vystup(cuzk_archiv.lms, "Lniště 1", True)
        finally:
            cuzk_archiv.archiv, cuzk_archiv.mista.stred, cuzk_archiv.mista.sjtsk, cuzk_archiv.lms_nahled = puvodni
        self.assertEqual(volano, [("LMS_1930_40_50_60s/ImageServer/query", "false"),
                                  ("LMS_1930_40_50_60s/ImageServer/query", "true"), "nahled"])
        self.assertIn("1949: 1× (W.1949.A.1)", text)
        self.assertIn("--nahled", text)


if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        shutil.rmtree(PROJEKT, ignore_errors=True)
