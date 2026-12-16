"""Adresy odkazů na webu (platnost.chyba_odkazu) a hostitel adresy (podminky.host_z). Bez internetu.

Z kořene repozitáře:  python3 -I tests/podminky/test_platnost_odkazy.py
(Windows: python -I -X utf8 …)
Původ: upravený tests/test_platnost_odkazy.py z vzoha/dejiny-domu-skill (commit eb7e19c, upstream #62 bod 1);
přidaný test host_z a chyby_menu (naše pole `za`).

Tvary, které prohlížeč čte jako cizí server, upstream změřil v Chrome 158 (a.href v dokumentu s <base>): „/\\x“, „\\/x“,
„\\\\x“ a „/<tab|LF|CR>/x“ vedou na x; ostatní řídicí a mezerové znaky uvnitř cesty zůstanou na vlastním webu."""
import os, sys, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared", "tools")
sys.path.insert(0, TOOLS)
from platnost import chyba_adresy_menu, chyba_odkazu, chyby_menu  # noqa: E402
from podminky import host_z, pravidlo  # noqa: E402

CIZI = ("//cizi.example/x", " //cizi.example/x", "/\\cizi.example/x", "\\/cizi.example/x", "\\\\cizi.example/x",
        "/\t/cizi.example/x", "/\n/cizi.example/x", "/\r/cizi.example/x", "/\r\n/cizi.example/x")
SKRIPT = ("javascript:alert(1)", "JaVaScRiPt:alert(1)", " javascript:alert(1)", "java\tscript:alert(1)",
          "\x01javascript:alert(1)", "data:text/html,x", "vbscript:x", "mailto:a@b.cz", "cizi.example/x")
DOBRE = ("https://cs.wikipedia.org/wiki/Ml%C3%BDn", "HTTP://example.org/", "/dum/12/", "#kotva",
         "/zajimavosti/#kaple-na-návsi", " /zdroj/lniste_1/ ", "https://example.org/a\\b", "/a\x0b/b", "/\xa0/x")


class Odkazy(unittest.TestCase):

    def test_cizi_server_odmitne_a_rekne_proc(self):
        for u in CIZI:
            c = chyba_odkazu(u)
            self.assertIsNotNone(c, repr(u))
            self.assertIn("cizí server", c, repr(u))

    def test_skript_a_jine_schema_odmitne(self):
        for u in SKRIPT:
            self.assertIsNotNone(chyba_odkazu(u), repr(u))

    def test_web_stranka_a_kotva_projdou(self):
        for u in DOBRE:
            self.assertIsNone(chyba_odkazu(u), repr(u))

    def test_prazdny_odkaz_neni_chyba(self):
        for u in (None, "", "   ", "\t"):
            self.assertIsNone(chyba_odkazu(u), repr(u))


class Menu(unittest.TestCase):

    def test_adresa_menu_jen_stranka_webu(self):
        for u in CIZI + SKRIPT + ("https://example.org/", "#kotva", "", None, "sousede/"):
            self.assertIsNotNone(chyba_adresy_menu(u), repr(u))
        for u in ("/sousede/", " /sousede/ ", "/zajimavosti/#kaple"):
            self.assertIsNone(chyba_adresy_menu(u), repr(u))

    def test_platne_menu_bez_chyb(self):
        for m in (None, {}, {"popisky": {"/zapisy/": "Prameny"}}, {"navic": []},
                  {"navic": [{"url": "/a/", "nazev": "A"}, {"url": "/b/", "nazev": "B", "za": "/obec/"}]}):
            self.assertEqual(chyby_menu(m), [], repr(m))

    def test_chybny_tvar_rekne_co(self):
        for m, cast in (("x", "menu musí být objekt"), ({"navic": {}}, "musí být seznam"), ({"navic": ["/a/"]}, "1. položka"),
                        ({"navic": [{"url": "/a/"}]}, "/a/: chybí nazev"), ({"navic": [{"nazev": "A"}]}, "A: adresa"),
                        ({"navic": [{"url": "//cizi.example/", "nazev": "A"}]}, "cizí server"),
                        ({"navic": [{"url": "/a/", "nazev": "A", "za": "obec"}]}, "A: za: adresa")):
            self.assertEqual(len(chyby_menu(m)), 1, repr(m))
            self.assertIn(cast, chyby_menu(m)[0])


class Hostitel(unittest.TestCase):

    def test_adresa_bez_hostitele_nepada(self):   # dřív AttributeError, shodil export_web.py i kontrola.py
        for u in ("/obec/", "//obec/", "https://", " /x/", "", None):
            self.assertIsInstance(host_z(u), str, repr(u))
            pravidlo(u)   # nesmí spadnout

    def test_hostitel_z_adresy_a_domeny(self):
        self.assertEqual(host_z("https://WWW.Example.org/a"), "www.example.org")
        self.assertEqual(host_z("example.org/a"), "example.org")
        self.assertEqual(host_z("Example.org"), "example.org")


if __name__ == "__main__":
    unittest.main()
