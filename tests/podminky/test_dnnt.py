"""Testy dnnt.py (tisk 20. století z Krameria NK): přístup, překlad dotazu pro ČDK, seznam stránek, čtecí list,
hledání adresy a vypnuté stahování DNNT. Bez internetu.

Z kořene repozitáře:  python3 -I tests/podminky/test_dnnt.py
Upstream (vzoha/dejiny-domu-skill, eb7e19c) k dnnt.py vlastní test nemá; tenhle je náš.
"""
import contextlib, io, os, sys, tempfile, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared", "tools")
sys.path.insert(0, TOOLS)
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="dnnt_stav_")   # brzda nesmí sahat na stav skutečných dotazů
import dnnt  # noqa: E402

PID = "uuid:0a1b2c3d-1111-2222-3333-444455556666"


def vystup(f, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        f(*a)
    return out.getvalue()


class PristupTest(unittest.TestCase):

    def test_dnnto_je_dnnt(self):
        self.assertEqual(dnnt.pristup({"dostupnost": "private", "dnnt-labels": ["dnnto"]}), "DNNT")

    def test_covid_je_jen_knihovna(self):   # dnnt=true platí i pro štítek „covid“, ten je dnes jen terminál
        self.assertEqual(dnnt.pristup({"dostupnost": "private", "dnnt": True, "dnnt-labels": ["covid"]}), "jen knihovna")

    def test_bez_stitku_rozhoduje_dnnt(self):
        self.assertEqual(dnnt.pristup({"dostupnost": "private", "dnnt": True}), "DNNT")
        self.assertEqual(dnnt.pristup({"dostupnost": "private"}), "jen knihovna")
        self.assertEqual(dnnt.pristup({"dostupnost": "public"}), "public")


class DotazTest(unittest.TestCase):

    def test_cdk_dotaz_prelozi_pole(self):
        self.assertEqual(dnnt.cdk_dotaz('(text_ocr:"Dlouhá 14") AND fedora.model:page AND datum_begin:[1925 TO 1940]'),
                         '(text_ocr:"Dlouhá 14") AND model:page AND date_range_start.year:[1925 TO 1940]')


class SeznamTest(unittest.TestCase):

    def test_divny_pid_a_klic_preskoci(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            out = dnnt.seznam(["../x=" + PID, "a=uuid:../../etc", "uuid:x/y"])
        self.assertEqual([k for k, _, _ in out], ["x"])   # klíč „../x“ zúžen na „x“, nikdy mimo složku
        self.assertIn("přeskočeno", err.getvalue())

    def test_tsv_verejne_jinde_cte_z_cdk(self):
        d = tempfile.mkdtemp()
        tsv = os.path.join(d, "s.tsv")
        open(tsv, "w", encoding="utf-8").write(
            "pid\tdatum\tstrana\tpristup\ttitul\tverejne\tknihovna\n"
            f"{PID}\t1936\t12\tDNNT\tAdresář\tuuid:ffff0000-aaaa\tmzk\n")
        (k, pid, url), = dnnt.seznam([tsv])
        self.assertEqual(k, "1936_12_0a1b2c3d")
        self.assertTrue(url.startswith(dnnt.CDK) and "uuid:ffff0000-aaaa" in url)


class CteciListTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.puvodni = dnnt.ROOT, dnnt.DIR
        dnnt.ROOT, dnnt.DIR = self.root, os.path.join(self.root, "pracovni", "dnnt")

    def tearDown(self):
        dnnt.ROOT, dnnt.DIR = self.puvodni

    def st(self, pristup, verejne=""):
        return dict(pid=PID, datum="1936", strana="12", pristup=pristup, titul='Adresář <b>"x"</b>',
                    verejne=verejne, knihovna="", uryvky=["Novák, [Dlouhá] 14"])

    def test_list_jen_s_neverejnymi_a_escapovany(self):
        vystup(dnnt.uloz, "dl14", [self.st("DNNT"), self.st("public"), self.st("DNNT", "uuid:ffff")])
        h = open(os.path.join(dnnt.DIR, "dl14.html"), encoding="utf-8").read()
        self.assertEqual(h.count('class="st"'), 1)   # veřejná a veřejná jinde nejsou ke čtení
        self.assertIn(f"https://ndk.cz/uuid/{PID}", h)
        self.assertNotIn("<b>\"x\"</b>", h)
        self.assertIn("nesmíte je kopírovat", h)
        self.assertEqual(len(open(os.path.join(dnnt.DIR, "dl14.tsv"), encoding="utf-8").read().splitlines()), 4)

    def test_stary_list_zmizi(self):
        vystup(dnnt.uloz, "dl14", [self.st("DNNT")])
        vystup(dnnt.uloz, "dl14", [self.st("public")])
        self.assertFalse(os.path.exists(os.path.join(dnnt.DIR, "dl14.html")))


class AdresaTest(unittest.TestCase):

    def test_rozdelena_adresa_bez_diakritiky_a_s_cp(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.txt"), "w", encoding="utf-8").write(
            "Obuvníci\nNovák Jan, Dlou-\nhá 14\nSvoboda, Dlouha čp. 16\nDvořák, Dlouhá 140\n")
        out = vystup(dnnt.adresa, d, "Dlouhá", ["14", "16"])
        self.assertIn("2 nálezů", out)   # 140 není 14
        self.assertIn("Obuvníci", out)


class PodminkyTest(unittest.TestCase):

    def test_js_a_rozbal_odmitne(self):
        for c in ("js", "rozbal"):
            with self.assertRaises(SystemExit) as e:
                dnnt.prikaz([c, PID])
            self.assertIn("zakazují", str(e.exception.code))


if __name__ == "__main__":
    unittest.main()
