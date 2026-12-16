"""Testy indexy.py (index knihy) a kontroly indexů v kontrola.py. Bez sítě.

Z kořene repozitáře:  python3 -I tests/podminky/test_indexy.py
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared")
OSOBY = 'P = {1: {"n": "Jan Novák", "st": "doc", "r": ["z1"], "f": ["* 1900 Lhota 1"]}}\nSIDE = []\nLINES = {}\nSAME = {}\n'
ZAZNAMY = [{"klic": "z1", "druh": "N", "datum": "1900-01-01", "nazev": "Křest", "shrnuti": "x"}]
RADKY = [
    {"typ": "Z", "snimek": 1, "datum": "1840-03-02", "obec": "Lhota 4", "osoby": "zemřelý: Jan Hora; otec: Josef Hora", "ostatni": "70 let", "jistota": "střední"},
    {"typ": "I", "snimek": 3, "strana": "12", "kniha": "Z 1836–1882", "osoby": "Hora Josef", "datum": "1850", "jistota": "nízká"},
]


class Indexy(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        for p in ("tools", "data", "pracovni"):
            os.makedirs(os.path.join(self.d, p))
        for f in ("indexy.py", "kontrola.py"):
            shutil.copy(os.path.join(SKILL, "tools", f), os.path.join(self.d, "tools"))
        self.zapis("data/STAV.md", "# Stav\n"); self.zapis("data/osoby.py", OSOBY)
        self.zapis("data/zaznamy.json", json.dumps(ZAZNAMY))
        self.zapis("data/svazky.json", json.dumps({"abc12345": {"svazek": "Lhota Z", "snimku": 5}}))
        self.zapis("pracovni/radky.json", json.dumps(RADKY))

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def zapis(self, cesta, text):
        with open(os.path.join(self.d, cesta), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def spust(self, nastroj, *arg):
        r = subprocess.run([sys.executable, "-I", "tools/" + nastroj, *arg], cwd=self.d, capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def test_pridej_hledej_stav(self):
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/radky.json", "--cetl", "claude-opus-5-5/high")
        self.assertEqual(rc, 0, out); self.assertIn("přidáno 2", out)
        self.assertIn("claude-opus-5-5/high 20", open(os.path.join(self.d, "data", "indexy", "abc12345.tsv"), encoding="utf-8").read())
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/radky.json")   # podruhé nic nepřidá
        self.assertEqual(rc, 0, out); self.assertIn("přidáno 0", out); self.assertIn("celkem 2", out)
        rc, out = self.spust("indexy.py", "hledej", "HORA")   # bez ohledu na velikost
        self.assertIn("shod 2", out); self.assertIn("→ Z 1836–1882", out); self.assertIn("vodítko, ne doklad", out)
        rc, out = self.spust("indexy.py", "hledej", "Hora", "--typ", "Z")
        self.assertIn("Celkem 1 shod", out); self.assertIn("vyřadil 1 shod v rejstříku", out)   # řádek I nezmizí potichu
        rc, out = self.spust("indexy.py", "hledej", "Hora", "--typ", "I")
        self.assertIn("Celkem 1 shod", out); self.assertNotIn("vyřadil", out)
        rc, out = self.spust("indexy.py", "hledej", "josef")   # i ve vazbách
        self.assertIn("zemřelý: Jan Hora", out)
        rc, out = self.spust("indexy.py", "hledej", "Novák")
        self.assertIn("Celkem 0 shod", out); self.assertIn("snímky 1–3", out)   # „nenalezeno“ nese pokrytí
        rc, out = self.spust("indexy.py", "stav")
        self.assertIn("s nízkou jistotou 1", out); self.assertIn("z 5 snímků", out)

    def test_stejnojmenni_z_ruznych_vsi_nejsou_shodni(self):
        r = {"typ": "I", "snimek": 2, "kniha": "Z", "osoby": "Novotný Jan", "jistota": "nízká"}
        self.zapis("pracovni/n.json", json.dumps([dict(r, obec="Třemošnice", strana="129"), dict(r, obec="Kněžice", strana="88"), dict(r, obec="Ronov", strana="32")]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/n.json")
        self.assertEqual(rc, 0, out); self.assertIn("přidáno 3", out)
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/n.json")   # tentýž řádek podruhé se přeskočí
        self.assertIn("přidáno 0", out); self.assertIn("celkem 3", out)

    def test_ruzne_znacky_knihy_se_vypisou(self):
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/radky.json")
        self.assertNotIn("Značky knihy", out)   # jedna značka (Z 1836–1882) – nic k hlášení
        self.zapis("pracovni/k.json", json.dumps([{"typ": "I", "snimek": 4, "kniha": "Lit. P", "osoby": "Hora Karel", "jistota": "nízká"}]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/k.json")
        self.assertEqual(rc, 0, out); self.assertIn("Značky knihy", out); self.assertIn("Lit. P (1)", out); self.assertIn("Z 1836–1882 (1)", out)

    def test_spatny_vstup_nic_nezapise(self):
        self.zapis("pracovni/zly.json", json.dumps([{"typ": "X", "snimek": "a", "osoby": "", "jistota": "?"}, {"typ": "I", "snimek": 9, "osoby": "A", "jistota": "nízká"}]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/zly.json")
        self.assertNotEqual(rc, 0); self.assertIn("typ musí být", out); self.assertIn("jistota musí být", out); self.assertIn("za koncem svazku", out); self.assertIn("musí mít knihu", out)
        self.assertFalse(os.path.exists(os.path.join(self.d, "data", "indexy")))
        rc, out = self.spust("indexy.py", "pridej", "nenicklic", "pracovni/radky.json")
        self.assertNotEqual(rc, 0); self.assertIn("není v data/svazky.json", out)

    def test_datum_a_kniha_ve_spatnem_tvaru(self):
        r = {"typ": "I", "snimek": 2, "osoby": "Hora Jan", "jistota": "nízká"}
        for zle, hlaska in ((dict(r, kniha="Z", datum="asi 1832"), "datum musí být"), (dict(r, kniha="1832"), "kniha je jen rok"),
                            (dict(r, kniha="1832[?]"), "kniha je jen rok"), (dict(r, kniha="Z", datum="8. 3. 1832"), "datum musí být")):
            self.zapis("pracovni/z.json", json.dumps([zle]))
            rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/z.json")
            self.assertNotEqual(rc, 0, zle); self.assertIn(hlaska, out)
        self.assertFalse(os.path.exists(os.path.join(self.d, "data", "indexy")))
        dobre = [dict(r, kniha="Z 1836–1882", datum=d) for d in ("1832", "1832-03", "1832-03-08", "")] + [dict(r, kniha="Z lit. L.P", snimek=3)]
        self.zapis("pracovni/d.json", json.dumps(dobre))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/d.json")
        self.assertEqual(rc, 0, out); self.assertIn("přidáno 5", out)

    def test_kontrola_hlida_klic_a_zahlavi(self):
        self.spust("indexy.py", "pridej", "abc12345", "pracovni/radky.json")
        rc, out = self.spust("kontrola.py")
        self.assertNotIn("indexy", out.replace("tools/indexy.py", ""), out)
        os.rename(os.path.join(self.d, "data", "indexy", "abc12345.tsv"), os.path.join(self.d, "data", "indexy", "zzz.tsv"))
        rc, out = self.spust("kontrola.py")
        self.assertEqual(rc, 1); self.assertIn("klíč 'zzz' není v data/svazky.json", out)
        self.zapis("data/indexy/abc12345.tsv", "spatne\thlavicka\n")
        rc, out = self.spust("kontrola.py")
        self.assertIn("nesedí záhlaví", out)

    def test_prechylena_jmena_a_cetl(self):
        self.zapis("pracovni/zeny.json", json.dumps([{"typ": "I", "snimek": 2, "kniha": "Z", "osoby": "Horová Josefa", "jistota": "vysoká", "cetl": "claude-opus-5-5/medium 2026-11-23"}]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/zeny.json")
        self.assertEqual(rc, 0, out)
        rc, out = self.spust("indexy.py", "hledej", "Hora")   # „Hora“ najde i „Horová“
        self.assertIn("Celkem 1 shod", out)
        rc, out = self.spust("indexy.py", "hledej", "Horová")
        self.assertIn("Celkem 1 shod", out)
        rc, out = self.spust("indexy.py", "hledej", "Horák")   # jiné příjmení se nespojí
        self.assertIn("Celkem 0 shod", out)
        self.zapis("pracovni/zly_cetl.json", json.dumps([{"typ": "I", "snimek": 2, "kniha": "Z", "osoby": "Hora X", "jistota": "vysoká", "cetl": "claude-opus (hlavní session) 2026-11-23"}]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/zly_cetl.json")
        self.assertNotEqual(rc, 0); self.assertIn("cetl musí být", out)

    def test_kontrola_nehlasi_historii_nastroju(self):
        self.zapis("todo.md", "- `trebon.py` odstraněn\n- ~~`stary.py` hotovo~~\n- nový krok přes `chybi.py`\n- aktualizace přes `novy_projekt.py`\n")
        rc, out = self.spust("kontrola.py")
        self.assertNotIn("trebon.py", out); self.assertNotIn("stary.py", out)
        self.assertIn("chybi.py", out); self.assertNotIn("novy_projekt.py", out)
        self.zapis("data/web.json", json.dumps({"nastroje_historie": ["chybi.py"]}))   # výjimka uživatele
        rc, out = self.spust("kontrola.py")
        self.assertNotIn("chybi.py", out)

    def test_rejstrik_po_pismenech(self):
        # rejstřík: N na snímku 3, S a W na snímku 4; přepsané je jen N
        rc, out = self.spust("indexy.py", "prepsano", "abc12345", "N")
        self.assertNotEqual(rc, 0); self.assertIn("Nejdřív zmapuj", out)   # bez mapy nejde
        rc, out = self.spust("indexy.py", "mapa", "abc12345", "N=3", "S=4-4", "W=4", "X=9")
        self.assertNotEqual(rc, 0); self.assertIn("za koncem svazku", out)   # nic se nezapíše
        self.assertFalse(os.path.exists(os.path.join(self.d, "data", "indexy", "abc12345.pismena.json")))
        rc, out = self.spust("indexy.py", "mapa", "abc12345", "N=3", "S=4-4", "W=4")
        self.assertEqual(rc, 0, out); self.assertIn("zmapováno 3", out)
        rc, out = self.spust("indexy.py", "hledej", "Svoboda")   # jen mapa, žádný řádek: i tak varuje
        self.assertIn("písmeno S (Svoboda) není přepsané (S na snímcích 4-4)", out)
        rc, out = self.spust("indexy.py", "prepsano", "abc12345", "N")
        self.assertEqual(rc, 0, out); self.assertIn("nemá index žádný řádek rejstříku", out)   # řádky N chybí
        self.zapis("pracovni/n.json", json.dumps([{"typ": "I", "snimek": 3, "kniha": "N 1800–1850", "osoby": "Novák Jan", "jistota": "vysoká"}]))
        self.spust("indexy.py", "pridej", "abc12345", "pracovni/n.json")
        rc, out = self.spust("indexy.py", "prepsano", "abc12345", "N")
        self.assertEqual(rc, 0, out); self.assertNotIn("nemá index", out)
        rc, out = self.spust("indexy.py", "hledej", "Nosek")   # přepsané písmeno: bez varování
        self.assertIn("Celkem 0 shod", out); self.assertIn("přepsaná N", out); self.assertNotIn("POZOR", out)
        rc, out = self.spust("indexy.py", "hledej", "Svoboda")
        self.assertIn("POZOR: písmeno S", out); self.assertIn("neshoda tady nic neznamená", out)
        rc, out = self.spust("indexy.py", "hledej", "Vávra")   # V nezmapované, W ano
        self.assertIn("písmeno V (Vávra) není přepsané (kde je, zatím není zmapováno)", out)
        self.assertIn("zkus i jiný tvar (Vávra): W na snímcích 4-4", out)
        rc, out = self.spust("indexy.py", "mapa", "abc12345", "N=3-4")   # změna snímků ruší přepsání
        self.assertIn("už nepočítám za přepsané", out)
        rc, out = self.spust("indexy.py", "stav")
        self.assertIn("přepsaná žádná", out)
        rc, out = self.spust("indexy.py", "prepsano", "abc12345", "vse", "3-4")
        rc, out = self.spust("indexy.py", "hledej", "Svoboda")
        self.assertIn("přepsaný celý", out); self.assertNotIn("POZOR", out)
        rc, out = self.spust("kontrola.py")
        self.assertNotIn("pismena.json", out, out)
        self.zapis("data/indexy/abc12345.pismena.json", '{"N": {"snimky": "tri"}}')
        rc, out = self.spust("kontrola.py")
        self.assertEqual(rc, 1); self.assertIn("abc12345.pismena.json: není ve tvaru", out)

    def test_nejiste_datum_se_zkrati(self):
        r = {"typ": "I", "snimek": 2, "kniha": "Z", "osoby": "Hora Jan", "jistota": "vysoká"}
        self.zapis("pracovni/d.json", json.dumps([dict(r, datum="1834-10-28[?]", ostatni="2 dny"), dict(r, datum="1907-01-2"), dict(r, datum="1832[?]"), dict(r, datum="1850-03")]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/d.json")
        self.assertEqual(rc, 0, out); self.assertIn("zkráceno na platný tvar u 3 ř.", out)
        with open(os.path.join(self.d, "data", "indexy", "abc12345.tsv"), encoding="utf-8") as f:
            radky = [x.rstrip("\n").split("\t") for x in f][1:]
        self.assertEqual([x[1] for x in radky], ["1834-10-28", "1907-01", "1832", "1850-03"])
        self.assertEqual(radky[0][5], "2 dny; datum čteno „1834-10-28[?]“")
        self.assertEqual([x[6] for x in radky], ["střední"] * 3 + ["vysoká"])   # správné datum jistotu nemění
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/d.json")   # opakovaný import nic nepřidá
        self.assertIn("přidáno 0", out)

    def test_dva_stejnojmenni_na_teze_strane(self):
        r = {"typ": "I", "snimek": 2, "kniha": "N", "osoby": "Malík Josef", "strana": "42", "jistota": "vysoká"}
        self.zapis("pracovni/m.json", json.dumps([r, r]))
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/m.json")
        self.assertIn("přidáno 2", out); self.assertIn("v dávce vícekrát", out)
        rc, out = self.spust("indexy.py", "pridej", "abc12345", "pracovni/m.json")
        self.assertIn("přidáno 0", out); self.assertIn("celkem 2", out)

    def test_vic_rozsahu_a_oddily(self):
        self.zapis("pracovni/k.json", json.dumps([{"typ": "I", "snimek": s, "kniha": "N", "osoby": f"Kos {s}", "jistota": "vysoká"} for s in (1, 2, 5)]))
        self.spust("indexy.py", "pridej", "abc12345", "pracovni/k.json")
        rc, out = self.spust("indexy.py", "mapa", "abc12345", "K=1-2,5", "H/N=3", "H/Z=4")
        self.assertEqual(rc, 0, out)
        with open(os.path.join(self.d, "data", "indexy", "abc12345.pismena.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["K"]["snimky"], "1-2,5-5")
        rc, out = self.spust("indexy.py", "prepsano", "abc12345", "K")
        self.assertEqual(rc, 0, out); self.assertNotIn("Pozor", out)   # snímky 3 a 4 mezi rozsahy písmenu nepatří
        self.spust("indexy.py", "prepsano", "abc12345", "H/N")
        rc, out = self.spust("indexy.py", "hledej", "Hora")
        self.assertIn("písmeno H (Hora) není přepsané celé (H/Z na snímcích 4-4)", out)
        self.spust("indexy.py", "prepsano", "abc12345", "H/Z")
        rc, out = self.spust("indexy.py", "hledej", "Hora")
        self.assertNotIn("POZOR", out)
        rc, out = self.spust("kontrola.py")
        self.assertNotIn("pismena.json", out)
        for zle in ("K=1-2,", "K=5-1", "K=1,9", "/N=1"):
            rc, out = self.spust("indexy.py", "mapa", "abc12345", zle)
            self.assertNotEqual(rc, 0, zle)

    def test_kontrola_pomocny_skript_a_velky_stav(self):
        os.makedirs(os.path.join(self.d, "pracovni", "pom_x"))
        self.zapis("pracovni/pom_x/x_norm.py", "")
        self.zapis("todo.md", "- převod `x_norm.py`, pak `chybi.py`\n")
        self.zapis("data/STAV.md", "# Stav\n\n**Stav 2026-12-16:** nový\n\npravidlo (Stav 2026-11-03: deset osob)\n")
        rc, out = self.spust("kontrola.py")
        self.assertNotIn("x_norm.py", out); self.assertIn("chybi.py", out); self.assertNotIn("STAV_archiv", out)
        self.zapis("data/STAV.md", "# Stav\n\n**Stav 2026-12-16:** nový\n\n- Stav 3. 11. 2026: starý\n")
        rc, out = self.spust("kontrola.py")
        self.assertIn("2 záznamy „Stav <datum>“", out); self.assertIn("STAV_archiv", out)
        self.zapis("data/STAV.md", "# Stav\n" + "x" * 26000)
        rc, out = self.spust("kontrola.py")
        self.assertIn("má 26 kB", out)

    def test_web_index_nebere(self):
        zdroj = open(os.path.join(SKILL, "tools", "export_web.py"), encoding="utf-8").read()
        self.assertNotIn("indexy", zdroj)   # index je pracovní vodítko, na web nepatří


if __name__ == "__main__":
    unittest.main()
