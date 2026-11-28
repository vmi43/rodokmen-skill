"""Testy fan_chart.py --stred: vějíř s jiným předkem uprostřed (přečíslování, zrcadlené větve, chyby). Bez sítě.

Z kořene repozitáře:  python3 -I tests/podminky/test_fan_chart.py
"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest

SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared")

OSOBY = """P = {
    1: dict(n="Adam Prvni", y="* 1990", st="doc", sex="M"),
    2: dict(n="Bohumil Prvni", y="1950–2010", st="doc"),
    3: dict(n="Cecilie Druha", y="1952–2015", st="doc"),
    4: dict(n="Dusan Prvni", y="1920–1980", st="doc"),
    5: dict(n="Eva Treti", y="1922–1990", st="prob"),
    8: dict(n="Frantisek Prvni", y="1890–1950", st="doc"),
    9: dict(n="Gabriela Ctvrta", y="1892–1960", st="doc"),
    10: dict(n="Hynek Treti", y="1895–1970", st="doc"),
    7: dict(n="nezname", st="unk"),
}
LINES = {8: ("Prvni", "Sedláci z Lhoty.")}
SAME = %s
"""


class FanChart(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fan-")
        os.makedirs(os.path.join(self.tmp, "tools"))
        os.makedirs(os.path.join(self.tmp, "data"))
        shutil.copy(os.path.join(SKILL, "tools", "fan_chart.py"), os.path.join(self.tmp, "tools"))
        self.data({})

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def data(self, same):
        with open(os.path.join(self.tmp, "data", "osoby.py"), "w", encoding="utf-8") as f:
            f.write(OSOBY % repr(same))

    def run_web(self, *extra, hrefs=None):
        hp = os.path.join(self.tmp, "hrefs.json")
        with open(hp, "w", encoding="utf-8") as f:
            json.dump(hrefs or {}, f)
        out = os.path.join(self.tmp, "v.svg")
        r = subprocess.run([sys.executable, "-I", os.path.join(self.tmp, "tools", "fan_chart.py"), out, "--web", hp, *extra],
                           capture_output=True, text=True)
        svg = ""
        if r.returncode == 0:
            with open(out, encoding="utf-8") as f:
                svg = f.read()
        return r, svg

    def stred_jmeno(self, svg):
        # jméno ve středu: první text s font-size 44
        return re.search(r'font-size="44"[^>]*>([^<]+)<', svg).group(1)

    def test_bez_stredu_beze_zmeny(self):
        r1, a = self.run_web()
        r2, b = self.run_web("--stred", "1")
        self.assertEqual((r1.returncode, r2.returncode), (0, 0), r1.stderr + r2.stderr)
        self.assertEqual(a, b)
        self.assertEqual(self.stred_jmeno(a), "Adam Prvni")

    def test_otec_uprostred(self):
        r, svg = self.run_web("--stred", "2", hrefs={"1": "/a", "2": "/b", "4": "/d", "8": "/f"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.stred_jmeno(svg), "Bohumil Prvni")
        for jm in ("Dusan Prvni", "Eva Treti", "Frantisek Prvni", "Gabriela Ctvrta", "Hynek Treti"):
            self.assertIn(jm, svg)
        for jm in ("Adam Prvni", "Cecilie Druha"):
            self.assertNotIn(jm, svg)
        self.assertIn("3 odkazů", r.stdout)            # /a mimo větev odpadne
        self.assertNotIn('href="/a"', svg)

    def test_zrcadlena_vetev_se_zkopiruje(self):
        # matčin otec (6) je tatáž osoba jako otcův otec (4): větev nad ním se bere z 4
        self.data({6: 4})
        r, svg = self.run_web("--stred", "3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.stred_jmeno(svg), "Cecilie Druha")
        for jm in ("Dusan Prvni", "Frantisek Prvni", "Gabriela Ctvrta"):
            self.assertIn(jm, svg)
        self.assertNotIn("Bohumil Prvni", svg)
        r, svg = self.run_web("--stred", "6")          # i zrcadlené číslo jde dát doprostřed
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.stred_jmeno(svg), "Dusan Prvni")

    def test_zrcadleni_uvnitr_vetve_zustane(self):
        # uvnitř větve otce: 10 = 8 (nesmysl genealogicky, ale testuje přečíslování SAME); vějíř nesmí spadnout
        self.data({10: 8})
        r, svg = self.run_web("--stred", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Hynek Treti", svg)           # slot 10 je zrcadlo 8, jeho vlastní údaj se nekreslí
        self.assertGreaterEqual(svg.count("Frantisek Prvni"), 2)

    def test_chyby(self):
        for arg in ("6", "7", "x"):                     # 6 není, 7 je neznámý, x není číslo
            r, _ = self.run_web("--stred", arg)
            self.assertNotEqual(r.returncode, 0, arg)
            self.assertIn("--stred" if arg == "x" else "uprostřed", r.stderr + r.stdout)


if __name__ == "__main__":
    unittest.main()
