"""Testy zarad.py: zařazení ručně stažených knih (obsah.txt, přejmenování, svazky.json). Bez sítě.

Z kořene repozitáře:  python3 -I tests/podminky/test_zarad.py
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared")

ARCHIVALIE = """jikev-pozemkova-kniha

Original title
Kniha gruntovní obce
Archival fund
Velkostatek Křinec
Date from to
1773 - 1853
Inventory number
2206
Signature
Nymburk 48
Scans
{n}

Localities
Jíkev / Jikew / Jikev

https://ebadatelna.soapraha.cz/pages/ArchivaliePage/archivalieId/1349/idx/{n}
"""
MATRIKA = """loucen-05

Date from to
1800 - 1850
Number of scans
2

https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/8084
"""
ARON = """Lhota 4321

Státní oblastní archiv v Hradci Králové: Sbírka matrik Východočeského kraje, sign.: 4321 (poř.č. 4301), 3.1862-11.1921

MATRIČNÍ MÍSTO
Lhota (Chrudim, Česko), obec v okrese Chrudim

https://aron.vychodoceskearchivy.cz/apu/1a2b3c4d-0000-4000-8000-000000000001/dao/1a2b3c4d-0000-4000-8000-000000000001/file/
"""


class Zarad(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, "tools")); os.makedirs(os.path.join(self.d, "data")); os.makedirs(os.path.join(self.d, "pracovni"))
        for f in ("zarad.py", "zapis.py"):
            shutil.copy(os.path.join(SKILL, "tools", f), os.path.join(self.d, "tools"))
        open(os.path.join(self.d, "data", "STAV.md"), "w").write("# Stav\n")
        self.sv(None)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def sv(self, nove):
        p = os.path.join(self.d, "data", "svazky.json")
        if nove is None:
            open(p, "w").write("{}\n")
        else:
            json.dump(nove, open(p, "w"), ensure_ascii=False)

    def cti_sv(self):
        return json.load(open(os.path.join(self.d, "data", "svazky.json"), encoding="utf-8"))

    def slozka(self, jmeno, obsah, soubory, kde="pracovni"):
        p = os.path.join(self.d, kde, jmeno)
        os.makedirs(p)
        if obsah is not None:
            open(os.path.join(p, "obsah.txt"), "w", encoding="utf-8").write(obsah)
        for f in soubory:
            open(os.path.join(p, f), "wb").write(b"\xff\xd8x")
        return p

    def spust(self, *arg):
        r = subprocess.run([sys.executable, "-I", "tools/zarad.py", *arg], cwd=self.d, capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def test_nahled_nic_nemeni(self):
        self.slozka("jikev-pozemkova-kniha", ARCHIVALIE.format(n=3), [f"jikev-{i:03d}.jpg" for i in (1, 2, 3)])
        rc, out = self.spust()
        self.assertEqual(rc, 0, out)
        self.assertIn("ebad_a_1349", out)
        self.assertTrue(os.path.isdir(os.path.join(self.d, "pracovni", "jikev-pozemkova-kniha")))
        self.assertEqual(self.cti_sv(), {})

    def test_z_knih_i_z_pracovni(self):
        # ručně stažené knihy se hledají v knihy/ i ve staré cestě pracovni/; obě skončí v knihy/
        self.slozka("loucen", MATRIKA, ["a1.jpg", "a2.jpg"], kde="knihy")
        self.slozka("jikev-pozemkova-kniha", ARCHIVALIE.format(n=1), ["a1.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out)
        knihy = sorted(os.listdir(os.path.join(self.d, "knihy")))
        self.assertEqual(knihy, ["ebad_8084_loucen_05_manual", "ebad_a_1349_jikev_pozemkova_kniha_manual"], out)
        self.assertEqual([n for n in os.listdir(os.path.join(self.d, "pracovni")) if not n.startswith(".")], [])
        self.assertEqual(set(self.cti_sv()), {"ebad_8084", "ebad_a_1349"})
        rc, out = self.spust()   # zařazené (_manual) už nehledá
        self.assertEqual(rc, 1, out); self.assertIn("Není co zařadit", out)

    def test_archivalie_proved(self):
        self.slozka("jikev-pozemkova-kniha", ARCHIVALIE.format(n=3), ["a-10.jpg", "a-2.jpg", "a-3.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out)
        cil = os.path.join(self.d, "knihy", "ebad_a_1349_jikev_pozemkova_kniha_manual")
        self.assertEqual(sorted(os.listdir(cil)), ["obsah.md", "obsah.txt", "s1.jpg", "s2.jpg", "s3.jpg"])
        z = self.cti_sv()["ebad_a_1349"]
        self.assertEqual((z["upload"], z["snimku"], z["typ"], z["portal"]), ("manual", 3, "archivalie", "eBadatelna"))
        self.assertIn("1773–1853", z["svazek"]); self.assertIn("sign. Nymburk 48", z["svazek"])
        self.assertEqual(z["popis"], "Jíkev")

    def test_archivalie_klic_z_projektu(self):
        self.sv({"archivalie_1349": {"svazek": "Jíkev, pozemková kniha", "archiv": "SOA Praha", "portal": "eBadatelna"}})
        self.slozka("jikev-pozemkova-kniha", ARCHIVALIE.format(n=1), ["x1.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out)
        self.assertTrue(os.path.isdir(os.path.join(self.d, "knihy", "archivalie_1349_jikev_manual")), out)
        self.assertEqual(self.cti_sv()["archivalie_1349"]["upload"], "manual")
        self.assertEqual(self.cti_sv()["archivalie_1349"]["archiv"], "SOA Praha")   # stará pole zůstala

    def ke_stazeni(self, radky):
        cesta = os.path.join(self.d, "data", "ke_stazeni.md")
        open(cesta, "w", encoding="utf-8").write("# Knihy ke stažení\n\n| Stav | Kniha | Matrika |\n|---|---|---|\n" + "\n".join(radky) + "\n")
        return cesta

    def test_ke_stazeni_odskrtne_jen_zarazenou_knihu(self):
        cesta = self.ke_stazeni([
            "| [ ] | Loučeň | https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/8084 |",
            "| [ ] | jiná Loučeň | https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/80841 |",
            "| [ ] | Lhota | https://aron.vychodoceskearchivy.cz/apu/1a2b3c4d-0000-4000-8000-000000000001 |"])
        self.slozka("loucen-05", MATRIKA, ["a.jpg", "b.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out)
        self.assertIn("odškrtnuto 1", out)
        r = open(cesta, encoding="utf-8").read().split("\n")
        self.assertIn("[x] zařazeno `ebad_8084`", [x for x in r if "| Loučeň |" in x][0])
        self.assertIn("[ ]", [x for x in r if "jiná Loučeň" in x][0])   # 80841 není 8084
        self.assertIn("[ ]", [x for x in r if "Lhota" in x][0])

    def test_ke_stazeni_aron_podle_apu(self):
        cesta = self.ke_stazeni(["| [ ] | Lhota | https://aron.vychodoceskearchivy.cz/apu/1a2b3c4d-0000-4000-8000-000000000001 |"])
        self.slozka("lhota", ARON, ["a.jpg"])
        rc, out = self.spust("--proved", "--ignoruj-pocet")
        self.assertEqual(rc, 0, out)
        self.assertIn("[x] zařazeno `1a2b3c4d`", open(cesta, encoding="utf-8").read())

    def test_ke_stazeni_bez_souboru_a_bez_radku(self):
        self.slozka("loucen-05", MATRIKA, ["a.jpg", "b.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("ke_stazeni", out)                      # projekt bez souboru: nic se nehlásí ani nezakládá
        self.assertFalse(os.path.exists(os.path.join(self.d, "data", "ke_stazeni.md")))
        shutil.rmtree(os.path.join(self.d, "knihy", "ebad_8084_loucen_05_manual"))
        cesta = self.ke_stazeni(["| [ ] | cizí | https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/1 |"])
        self.slozka("loucen-05", MATRIKA, ["a.jpg", "b.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out)
        self.assertIn("nic neodškrtnuto", out)
        self.assertNotIn("[x]", open(cesta, encoding="utf-8").read())

    def test_nahled_neodskrtava(self):
        cesta = self.ke_stazeni(["| [ ] | Loučeň | https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/8084 |"])
        self.slozka("loucen-05", MATRIKA, ["a.jpg", "b.jpg"])
        rc, out = self.spust()
        self.assertEqual(rc, 0, out)
        self.assertNotIn("[x]", open(cesta, encoding="utf-8").read())

    def test_pocet_nesedi(self):
        p = self.slozka("jikev-pozemkova-kniha", ARCHIVALIE.format(n=5), ["a1.jpg", "a2.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 1); self.assertIn("PROBLÉM: počet snímků", out)
        self.assertTrue(os.path.isdir(p)); self.assertEqual(self.cti_sv(), {})
        rc, out = self.spust("--proved", "--ignoruj-pocet")
        self.assertEqual(rc, 0, out); self.assertEqual(self.cti_sv()["ebad_a_1349"]["snimku"], 2)

    def test_matrika_a_rozpor_nazvu(self):
        self.sv({"ebad_8084": {"svazek": "Žleby 27", "archiv": "x", "portal": "eBadatelna"}})
        self.slozka("zleby-27", MATRIKA, ["s-1.jpg", "s-2.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 1); self.assertIn("se liší od svazky.json", out)
        self.assertTrue(os.path.isdir(os.path.join(self.d, "pracovni", "zleby-27")))   # nic se neudělalo

    def test_aron_apu8_a_stare_cesty(self):
        self.slozka("aron-lhota", ARON, ["CZ_215000010_00190_1a2b3c4d_00001_sign-4321.jpg", "CZ_215000010_00190_1a2b3c4d_00002_sign-4321.jpg"])
        self.slozka("aron_1a2b3c4d", None, ["s1.jpg"])   # strojová kopie
        open(os.path.join(self.d, "data", "STAV.md"), "w").write("čti pracovni/aron-lhota/s1.jpg\n")
        rc, out = self.spust("pracovni/aron-lhota")
        self.assertEqual(rc, 0, out)
        self.assertIn("strojová kopie: pracovni/aron_1a2b3c4d", out); self.assertIn("data/STAV.md:1", out)
        rc, out = self.spust("pracovni/aron-lhota", "--proved")
        self.assertEqual(rc, 0, out)
        self.assertTrue(os.path.isdir(os.path.join(self.d, "knihy", "aron_1a2b3c4d_lhota_4321_manual")), out)
        z = self.cti_sv()["1a2b3c4d"]
        self.assertTrue(z["url"].endswith("/apu/1a2b3c4d-0000-4000-8000-000000000001"))
        self.assertIn("3.1862-11.1921", z["svazek"])
        self.assertTrue(os.path.isdir(os.path.join(self.d, "pracovni", "aron_1a2b3c4d")))   # strojovou kopii nemaže

    def test_neznamy_odkaz_a_bez_obsahu(self):
        self.slozka("neco", "bez odkazu\n", ["a.jpg"])
        rc, out = self.spust(); self.assertEqual(rc, 1); self.assertIn("není odkaz", out)
        self.slozka("prazdna", None, ["a.jpg"])
        rc, out = self.spust("pracovni/prazdna"); self.assertEqual(rc, 1); self.assertIn("chybí obsah.txt", out)


    def test_aron_svazek_bez_obce_neni_problem(self):
        self.sv({"1a2b3c4d": {"archiv": "SOA Hradec Králové", "portal": "ARON", "snimku": 2,
                              "svazek": "Sbírka matrik Východočeského kraje, sign.: 4321 (poř.č. 4301), 3.1862-11.1921",
                              "url": "https://aron.vychodoceskearchivy.cz/apu/1a2b3c4d-0000-4000-8000-000000000001"}})
        self.slozka("aron-lhota", ARON, ["a-1.jpg", "a-2.jpg"])
        rc, out = self.spust("pracovni/aron-lhota")
        self.assertEqual(rc, 0, out); self.assertNotIn("PROBLÉM", out)
        self.assertIn("aron_1a2b3c4d_lhota_4321_manual", out)   # název složky z obsah.txt, ne ze svazky.json
        # jiná signatura ve svazky.json = opravdu jiný svazek
        self.sv({"1a2b3c4d": {"portal": "ARON", "snimku": 2, "svazek": "Sbírka matrik, sign.: 1234"}})
        rc, out = self.spust("pracovni/aron-lhota")
        self.assertEqual(rc, 1); self.assertIn("se liší od svazky.json", out)

    def test_pocet_snimku_ebadatelna_archivalie(self):
        obsah = ARCHIVALIE.format(n=3).replace("Scans\n3", "Snímky\n3")
        self.slozka("jikev-pozemkova-kniha", obsah, ["a-1.jpg", "a-2.jpg"])
        rc, out = self.spust()
        self.assertEqual(rc, 1); self.assertIn("počet snímků: ve složce 2, podle obsah.txt 3", out)

    def test_prikaz_ke_smazani_kopie(self):
        self.slozka("aron-lhota", ARON, ["a-1.jpg", "a-2.jpg"])
        k = self.slozka("aron_1a2b3c4d", None, ["s1.jpg", "s2.jpg", "stahovani.log"])
        rc, out = self.spust("pracovni/aron-lhota")
        self.assertIn("rm -r 'pracovni/aron_1a2b3c4d'", out)
        open(os.path.join(k, "poznamky.txt"), "w").write("x")
        rc, out = self.spust("pracovni/aron-lhota")
        self.assertNotIn("rm -r", out); self.assertIn("jiné soubory", out)
        self.assertTrue(os.path.isdir(k))   # nic nemaže

    def matrika(self, prvni="Zleby 16", puvodce="Žleby (Římskokatolická církev)", n=2):
        return (f"{prvni}\n\nPůvodní název\nD\nPůvodce\n{puvodce}\nNarození / index\n1839 - 1872\n---\nOddaní / index\n---\n---\n"
                f"Zemřelí / index\n1839 - 1872\n1839 - 1880\nPočet snímků\n{n}\n\nObecný popis matriky\n1/1839-12/1839, s. 4-7, pag. 1-4\n\n2/1840, s. 8\n"
                "Informace o nematričních zápisech\n---\n\nLokality\nBratčice\nVinaře\n\nhttps://ebadatelna.soapraha.cz/pages/MatrikaPage/idx/1/matrikaId/10122\n")

    def test_nazev_a_rozvrzeni_z_poli_stranky(self):
        self.slozka("zleby", self.matrika(), ["a1.jpg", "a2.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out); self.assertNotIn("neodpovídá původci", out)
        z = self.cti_sv()["ebad_10122"]
        self.assertEqual(z["svazek"], "Žleby 16, N, Z 1839–1872, rejstřík Z 1839–1880, původní název D")
        self.assertEqual(z["popis"], "Bratčice, Vinaře")
        with open(os.path.join(self.d, "knihy", "ebad_10122_zleby_16_manual", "obsah.md"), encoding="utf-8") as f:
            md = f.read()
        self.assertIn("pag. 1-4\n\n2/1840, s. 8\n```", md); self.assertNotIn("nematričních", md)

    def test_preklep_v_nazvu(self):
        self.slozka("zleby", self.matrika(prvni="Zlebu 16"), ["a1.jpg", "a2.jpg"])
        rc, out = self.spust()
        self.assertEqual(rc, 0, out); self.assertIn("„Zlebu 16“ neodpovídá původci „Žleby“", out)

    def test_podruhe_stazena_kniha(self):
        self.slozka("zleby", self.matrika(), ["a1.jpg", "a2.jpg"])
        self.spust("--proved")
        p = self.slozka("zleby znovu", self.matrika(), ["b1.jpg", "b2.jpg"], kde="knihy")
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 1); self.assertIn("všech 2 snímků je bajtově shodných", out); self.assertIn("rm -r 'knihy/zleby znovu'", out)
        self.assertTrue(os.path.isdir(p))   # nic nemaže
        with open(os.path.join(p, "b2.jpg"), "wb") as f:
            f.write(b"jiny")
        rc, out = self.spust()
        self.assertIn("liší se 1 z 2 snímků (např. č. 2)", out); self.assertNotIn("rm -r", out)

    def test_ke_stazeni_podle_nazvu(self):
        cesta = self.ke_stazeni([
            "| [ ] | **Žleby 16** (narození; viz Žleby 160) | – |",
            "| [ ] | Žleby 160 | – |",
            "| [ ] | jiná, rejstřík je v Žleby 16 | – |"])
        self.slozka("zleby", self.matrika(), ["a1.jpg", "a2.jpg"])
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out); self.assertIn("odškrtnuto 1", out)
        with open(cesta, encoding="utf-8") as f:
            r = f.read().split("\n")
        self.assertIn("[x] zařazeno `ebad_10122`", r[4]); self.assertIn("matrikaId/10122 |", r[4])
        self.assertIn("[ ]", r[5]); self.assertIn("[ ]", r[6])

    def test_ke_stazeni_podle_nazvu_nehada(self):
        cesta = self.ke_stazeni(["| [ ] | Žleby 16 | – |", "| [ ] | rejstřík | eBadatelna – id doplnit (Žleby 16) |"])
        self.slozka("zleby", self.matrika(), ["a1.jpg", "a2.jpg"])
        rc, out = self.spust("--proved")
        self.assertIn("nic neodškrtnuto", out)
        with open(cesta, encoding="utf-8") as f:
            self.assertNotIn("[x]", f.read())

    def test_prehled_stazenych_knih(self):
        shutil.copy(os.path.join(SKILL, "tools", "prehled_svazku.py"), os.path.join(self.d, "tools"))
        self.sv({"1a2b3c4d": {"archiv": "SOA Hradec Králové – Sbírka", "portal": "ARON", "snimku": 9, "svazek": "Sbírka matrik, sign.: 4321, 1862-1921", "popis": "matrika NAROZENÝCH | Lhota"},
                 "mapa1": {"archiv": "ČÚZK", "svazek": "Mapa"}})
        self.ke_stazeni(["| [ ] | Čekající 5 | – |", "| [x] hotovo | Stará 1 | – |"])
        self.slozka("zleby", self.matrika(), ["a1.jpg", "a2.jpg"])
        self.slozka("aron_1a2b3c4d_lhota_4321_manual", None, ["s1.jpg"], kde="knihy")
        rc, out = self.spust("--proved")
        self.assertEqual(rc, 0, out); self.assertIn("2 knih (1 celých), 1 čeká", out)
        with open(os.path.join(self.d, "data", "stazene_svazky.md"), encoding="utf-8") as f:
            t = f.read()
        self.assertIn("| Žleby | Žleby 16: N, Z 1839–1872", t); self.assertIn("| 2 | celá |", t)
        self.assertIn("| Lhota | Lhota 4321: N 1862-1921 | 9 | neúplná (1 z 9) | matrika NAROZENÝCH / Lhota |", t)
        self.assertIn("Čekající 5", t); self.assertNotIn("Stará 1", t); self.assertNotIn("Mapa", t)


if __name__ == "__main__":
    unittest.main()
