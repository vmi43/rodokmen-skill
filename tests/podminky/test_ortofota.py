"""Testy ortofota.py (letecké snímky nad domem po letech od 1998): ročníky, poznání prázdného a chybného snímku,
výběr krajských ročníků jen tam, kde je ČÚZK nemá, a zápis do mapy.json jen u ČÚZK. Bez internetu (služby jsou
nahrazené), potřebuje ImageMagick na výrobu zkušebních JPEG.

Z kořene repozitáře:  python3 -I tests/podminky/test_ortofota.py
Upstream (vzoha/dejiny-domu-skill, eb7e19c) k ortofota.py vlastní test nemá; tenhle je náš.
"""
import contextlib, io, json, os, subprocess, sys, tempfile, unittest
from unittest import mock

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared", "tools")
sys.path.insert(0, TOOLS)
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="ortofota_stav_")   # brzda nesmí sahat na stav skutečných dotazů
import ortofota  # noqa: E402
from ramecek import magick  # noqa: E402

PX = 400
TMP = tempfile.mkdtemp(prefix="ortofota_test_")


def jpeg(nazev, *barva):
    out = os.path.join(TMP, nazev)
    subprocess.run([magick(), "-size", f"{PX}x{PX}", *barva, out], check=True)
    with open(out, "rb") as f:
        return f.read()


SNIMEK = jpeg("snimek.jpg", "plasma:")         # pestrý obraz = skutečný snímek (velký soubor)
PRAZDNY = jpeg("prazdny.jpg", "xc:#808080")    # jednobarevný = mimo snímkování (malý soubor)


def vystup(f, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            f(*a, **k)
        except SystemExit as e:
            return out.getvalue(), e
    return out.getvalue(), None


class VrstvyTest(unittest.TestCase):

    def test_cuzk_vsechny_roky_a_prvni(self):
        v = ortofota.vrstvy()
        cuzk = [k for k in v if k.startswith("cuzk_")]
        self.assertEqual(cuzk, [f"cuzk_{r}" for r in range(1998, 2024)])
        self.assertEqual(list(v)[:26], cuzk)   # ČÚZK první: krajský rok jen, když ho ČÚZK nemá
        self.assertIsNone(v["cuzk_2010"].kraj)

    def test_kraje(self):
        v = ortofota.vrstvy()
        self.assertEqual(v["jc_2025"].kraj, 35)
        self.assertEqual(v["jmk_2000"].adresy, [ortofota.JMK.format("Blansko_2000"), ortofota.JMK.format("Vyskov_2000")])

    def test_citace(self):
        v = ortofota.vrstvy()
        self.assertEqual(ortofota.citace(v["cuzk_2005"]), "ČÚZK, 2005")
        self.assertEqual(ortofota.citace(v["zk_2014"]), "Zlínský kraj, ortofoto 2014")

    def test_klic_skupiny(self):
        self.assertEqual(ortofota.klic_skupiny("Ves z letadla 1952–dnes"), "ves_z_letadla_1952_dnes")


class SnimekTest(unittest.TestCase):

    def test_snimek_a_prazdny(self):
        self.assertTrue(ortofota.snimek(SNIMEK, PX))
        self.assertFalse(ortofota.snimek(PRAZDNY, PX))

    def test_chyba_sluzby(self):
        with self.assertRaises(ortofota.ChybaSluzby):
            ortofota.snimek(b"<ServiceExceptionReport>Layer 1997 not found</ServiceExceptionReport>", PX)

    def test_jina_velikost(self):
        with self.assertRaises(ortofota.ChybaSluzby):
            ortofota.snimek(SNIMEK, PX * 2)

    def test_parametry(self):
        bbox = (-700100.0, -1050100.0, -699900.0, -1049900.0)
        q = ortofota.parametry(ortofota.CUZK_WMS, bbox, PX)
        self.assertEqual((q["SRS"], q["WIDTH"], q["BBOX"]), ("EPSG:5514", PX, "-700100.0,-1050100.0,-699900.0,-1049900.0"))
        q = ortofota.parametry(ortofota.JMK.format(2006), bbox, PX)
        self.assertEqual((q["bboxSR"], q["size"], q["f"]), (5514, f"{PX},{PX}", "image"))


class SerieTest(unittest.TestCase):
    """Dům v Jihomoravském kraji: ČÚZK má 2003 a 2009, kraj 2003 a 2006 → kraj jen 2006, ostatní kraje vůbec."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ortofota_projekt_")
        self.dotazy = []

    def get(self, url, params, binary=False):
        self.dotazy.append(url)
        if url == ortofota.CUZK_WMS:
            return SNIMEK if params["LAYERS"] in ("2003", "2009") else PRAZDNY
        if url in (ortofota.JMK.format(2003) + "/export", ortofota.JMK.format(2006) + "/export"):
            return SNIMEK
        return PRAZDNY

    def spust(self, bez_dat=0.0, skupina=None):
        with mock.patch.object(ortofota, "ROOT", self.root), \
             mock.patch.object(ortofota, "get", self.get), \
             mock.patch.object(ortofota, "kraj", lambda lat, lon: 116), \
             mock.patch.object(ortofota, "podil_bez_dat", lambda out: bez_dat), \
             mock.patch.object(ortofota.mista, "stred", lambda m: (49.0, 16.6)), \
             mock.patch.object(ortofota.mista, "sjtsk", lambda lat, lon: (-700000.0, -1050000.0)), \
             mock.patch.object(ortofota, "zapsat", lambda hotove, sk, bbox: self.zapsane.extend(k for k, _, _ in hotove)):
            self.zapsane = []
            return vystup(ortofota.serie, "Obec 12", 100, PX, skupina=skupina)

    def test_kraj_jen_chybejici_roky(self):
        out, konec = self.spust(skupina="dum")
        self.assertIsNone(konec, out)
        self.assertEqual(self.zapsane, ["cuzk_2003", "cuzk_2009", "jmk_2006"])
        self.assertNotIn(ortofota.JMK.format(2003) + "/export", self.dotazy)   # rok, který ČÚZK má, se z kraje nestahuje
        self.assertFalse(any("kraj-jihocesky" in u or "plzensky" in u or "zlinsky" in u for u in self.dotazy))
        self.assertIn("prázdné cuzk_1998", out)
        self.assertIn("Krajské snímky: licence není zveřejněná", out)
        nazev = "cuzk_2003_r100_400px_700000_1050000.jpg"
        self.assertTrue(os.path.exists(os.path.join(self.root, "pracovni", "ortofota", nazev)))

    def test_neuplny_snimek_se_nezapise(self):
        out, konec = self.spust(bez_dat=0.4, skupina="dum")
        self.assertEqual(self.zapsane, [])
        self.assertIn("neúplné cuzk_2003", out)

    def test_chyba_sluzby_skonci_s_poctem(self):
        puvodni = self.get

        def get(url, params, binary=False):
            if url == ortofota.CUZK_WMS and params["LAYERS"] == "2010":
                return b"<html>503</html>"
            return puvodni(url, params, binary)
        self.get = get
        out, konec = self.spust()
        self.assertIn("CHYBA   cuzk_2010", out)
        self.assertIn("Nestažené vrstvy: 1", str(konec))


class ZapsatTest(unittest.TestCase):

    def test_kraj_se_nezapise_cuzk_s_citaci(self):
        v = ortofota.vrstvy()
        volani = []

        def run(args, **k):
            volani.append((args, k.get("input")))
            return subprocess.CompletedProcess(args, 0, stdout="zapsáno", stderr="")
        bbox = (-700100.0, -1050100.0, -699900.0, -1049900.0)
        with mock.patch.object(ortofota.subprocess, "run", run):
            out, konec = vystup(ortofota.zapsat, [("cuzk_2003", v["cuzk_2003"], "a.jpg"), ("jmk_2006", v["jmk_2006"], "b.jpg")],
                                "Ves z letadla", bbox)
        self.assertIsNone(konec)
        self.assertIn("nezapsáno jmk_2006", out)
        zapisy = [json.loads(i) for a, i in volani if i]
        self.assertEqual(len(zapisy), 1)
        z = zapisy[0]
        self.assertEqual(z["img"], "mapa_ves_z_letadla_cuzk_2003")
        self.assertEqual((z["rok"], z["skupina"], z["zdroj"]), ("2003", "Ves z letadla", "ČÚZK, 2003, archivní ortofoto ČR (CC BY 4.0)"))
        self.assertEqual(z["vyrez"], {"crs": "EPSG:5514", "bbox": list(bbox)})
        self.assertTrue(any(a[2].endswith("vyrez.py") and a[-1] == "mapa_ves_z_letadla_cuzk_2003" for a, _ in volani))


class PodminkyTest(unittest.TestCase):

    def test_servery_v_podminkach(self):   # brzda a podminky.py musí servery nástroje znát
        with open(os.path.join(TOOLS, "podminky.json"), encoding="utf-8") as f:
            portaly = json.load(f)["portaly"]
        for url, vyrez in ((ortofota.CUZK_WMS, "ano"), (ortofota.JC.format(2025), "souhlas"), (ortofota.PK.format(2011), "souhlas"),
                           (ortofota.JMK.format(2018), "souhlas"), (ortofota.ZK.format(2014), "souhlas")):
            host = url.split("/")[2]
            self.assertIn(host, portaly, host)
            self.assertEqual(portaly[host]["vyrez"], vyrez, host)
            self.assertTrue(portaly[host]["dotazy"] and portaly[host]["obrazky"], host)

if __name__ == "__main__":
    unittest.main()
