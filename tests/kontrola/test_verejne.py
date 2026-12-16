"""Test pole `verejne` u fotek v tools/kontrola.py: jiná hodnota než true/false je chyba, u webu bez přihlášení
upozornění na fotky bez `verejne` (za přihlášením ne); špatný odkaz v údajích o snímku (`url`, `licence_url`).
Upozornění potřebují tools/platnost.py vedle kontroly.

Z kořene repozitáře, testovaná kontrola je argument:
  python3 -I tests/kontrola/test_verejne.py shared/tools/kontrola.py
  (Windows: python -I -X utf8 …)
Nic nestahuje, jen standardní knihovna. Původ: upstream vzoha/dejiny-domu-skill eb7e19c; `hosting` viz tests/web/test_novinky_hosting.py.
"""
import json, os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
PLATNOST = os.path.join(os.path.dirname(KONTROLA), "platnost.py")
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kontrola(dokumenty, prihlaseni, web_navic=None):
    """Postaví projekt s fotkami a nastavením přihlášení a vrátí (návratový kód, výstup kontrola.py)."""
    tmp = tempfile.mkdtemp(prefix="kontrola_verejne_")
    try:
        zapis(os.path.join(tmp, "data", "osoby.py"), "P = {1: dict(n='Jan Novák', st='fam')}\n")
        zapis(os.path.join(tmp, "data", "dokumenty.json"), json.dumps(dokumenty, ensure_ascii=False))
        zapis(os.path.join(tmp, "data", "web.json"), json.dumps({"nazev": "Test", "prihlaseni": prihlaseni, **(web_navic or {})}))
        for d in dokumenty:
            zapis(os.path.join(tmp, "vyrezy", d["img"] + ".jpg"), "x")
        os.makedirs(os.path.join(tmp, "tools"))
        shutil.copy(KONTROLA, os.path.join(tmp, "tools", "kontrola.py"))
        shutil.copy(PLATNOST, os.path.join(tmp, "tools", "platnost.py"))
        r = subprocess.run(PY + [os.path.join(tmp, "tools", "kontrola.py")], capture_output=True, text=True,
                           encoding="utf-8")
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pripad(popis, ok, vystup):
    VYSLEDKY.append(ok)
    print(("  [OK] " if ok else "  [CHYBA] ") + popis + ("" if ok else "\n" + vystup))


FOTKY = [{"img": "f_ano", "popis": "a", "verejne": True}, {"img": "f_ne", "popis": "b", "verejne": False},
         {"img": "f_bez", "popis": "c"}, {"img": "f_skryta", "popis": "d", "skryt": True}]

rc, out = kontrola(FOTKY, {"otevreny": True})
pripad("otevřený web: upozorní jen na fotku bez verejne (ne skrytou), kontrola projde",
       rc == 0 and "1 fotek bez verejne (f_bez)" in out and "f_skryta" not in out, out)

rc, out = kontrola(FOTKY, {})
pripad("bez odpovědi (brána vypnutá): upozorní taky", rc == 0 and "1 fotek bez verejne (f_bez)" in out, out)

rc, out = kontrola(FOTKY, {"odpoved": "lipa"})
pripad("web za přihlášením: bez upozornění", rc == 0 and "bez verejne" not in out, out)

rc, out = kontrola([{"img": "f_x", "popis": "x", "verejne": "ne"}], {"odpoved": "lipa"})
pripad("verejne jiné než true/false je chyba", rc != 0 and "verejne = 'ne' – má být true nebo false" in out, out)

# Údaje o snímku: odkaz v url / licence_url mimo http(s), /… a #… kontrola vypíše (export ho vynechá).
rc, out = kontrola([{"img": "f_u", "popis": "u", "url": "javascript:alert(1)", "licence_url": "https://x.cz/l"},
                    {"img": "f_v", "popis": "v", "url": "https://x.cz/a", "licence_url": "/licence/"}], {"odpoved": "lipa"})
pripad("špatný odkaz v údajích o snímku vypíše, dobrý ne", rc == 0 and "dokument f_u: url: odkaz 'javascript:alert(1)'" in out
       and "f_v:" not in out and "licence_url:" not in out, out)

# Galerie: par na fotku mimo dokumenty.json a skupina mimo web.json → galerie.skupiny jsou upozornění (platnost.chyby_galerie).
rc, out = kontrola([{"img": "f_t", "popis": "t", "par": "f_d", "skupina": "tehdy"}, {"img": "f_d", "popis": "d"},
                    {"img": "f_p", "popis": "p", "par": "f_nic", "skupina": "jina"}], {"odpoved": "lipa"},
                   {"galerie": {"skupiny": [{"id": "tehdy", "nazev": "Tehdy a dnes"}]}})
pripad("galerie: par mimo seznam a neznámou skupinu vypíše, platnou dvojici ne", rc == 0
       and "dokument f_p: par „f_nic“" in out and "dokument f_p: skupina „jina“" in out and "f_t:" not in out, out)

# Vlastní položky menu (platnost.chyby_menu): špatná adresa je chyba, správná projde.
rc, out = kontrola([], {"odpoved": "lipa"}, {"menu": {"navic": [{"url": "https://x.cz/", "nazev": "Cizí"}]}})
pripad("menu.navic s adresou mimo web je chyba", rc != 0 and "web.json: menu.navic Cizí: adresa musí začínat /" in out, out)
rc, out = kontrola([], {"odpoved": "lipa"}, {"menu": {"navic": [{"url": "/sousede/", "nazev": "Sousedé", "za": "/obec/"}]}})
pripad("menu.navic se stránkou webu projde", rc == 0 and "menu.navic" not in out, out)

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
