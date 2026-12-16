"""Test upozornění na pracovní poznámky v textech webu v tools/kontrola.py: cesty projektu (data/, zdroje/, ~/),
soubory .py a .json a „na web ne…“ v příbězích, deníku, zajímavostech, faktech osob a poznámkách domů. Komentáře
<!-- … --> a webové adresy se nehlásí. Převzato z upstreamu vzoha/dejiny-domu-skill (eb7e19c), u nás navíc osoby.

Z kořene repozitáře, testovaná kontrola je argument:
  python3 -I tests/kontrola/test_pracovni_stopy.py shared/tools/kontrola.py
  (Windows: python -I -X utf8 …)
Nic nestahuje, jen standardní knihovna.
"""
import os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []
OSOBY = "P = {1: dict(n='Jan Novák', st='fam', f=[%r])}\nSIDE = [dict(n='Josef Novák', k=1, t=%r)]\n"


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kontrola(soubory=None, fakt="Rolník v Holicích.", bocni="Bratr Jana.", domy=None):
    """Postaví projekt s texty a vrátí (návratový kód, výstup kontrola.py)."""
    tmp = tempfile.mkdtemp(prefix="kontrola_stopy_")
    try:
        zapis(os.path.join(tmp, "data", "osoby.py"), OSOBY % (fakt, bocni))
        if domy:
            zapis(os.path.join(tmp, "data", "domy.py"), domy)
        for jmeno, text in (soubory or {}).items():
            zapis(os.path.join(tmp, "data", jmeno), text)
        os.makedirs(os.path.join(tmp, "tools"))
        shutil.copy(KONTROLA, os.path.join(tmp, "tools", "kontrola.py"))
        r = subprocess.run(PY + [os.path.join(tmp, "tools", "kontrola.py")], capture_output=True, text=True,
                           encoding="utf-8")
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pripad(popis, ok, vystup):
    VYSLEDKY.append(ok)
    print(("  [OK] " if ok else "  [CHYBA] ") + popis + ("" if ok else "\n" + vystup))


HLASKA = "pracovní poznámka na webu"

rc, out = kontrola({"pribeh.md": "# Příběh\n\nJan se narodil v Holicích.\n", "zajimavosti.md": "Kovářství.\n"})
pripad("čisté texty: bez upozornění", rc == 0 and HLASKA not in out, out)

rc, out = kontrola({"pribeh_kovari.md": "Jan byl kovář (viz zdroje/kovar.jpg a prepisy.json).\n"})
pripad("příběh s cestou a souborem dat: upozornění, ne chyba, s nálezy",
       rc == 0 and f"pribeh_kovari.md: {HLASKA} (prepisy.json, zdroje/)" in out, out)

rc, out = kontrola({"research_log.md": "| 1 | hledáno přes aron_search.py |\n"})
pripad("deník s názvem nástroje: upozornění", rc == 0 and f"research_log.md: {HLASKA} (aron_search.py)" in out, out)

rc, out = kontrola({"zajimavosti.md": "Tohle na web nedávat.\n"})
pripad("„na web ne…“: upozornění", rc == 0 and f"zajimavosti.md: {HLASKA} (na web nedávat)" in out, out)

rc, out = kontrola({"pribeh.md": "Jan.<!-- zdroj: data/osoby.py, ~/stazene -->\n\nOdkaz https://example.org/data/x.json\n"})
pripad("komentář <!-- … --> a webová adresa: bez upozornění", rc == 0 and HLASKA not in out, out)

rc, out = kontrola(fakt="Křest viz vyrezy/holice_krest.jpg")
pripad("fakt osoby s cestou: upozornění (rozšíření nad upstream)",
       rc == 0 and f"osoby.py osoba 1: {HLASKA} (vyrezy/)" in out, out)

rc, out = kontrola(bocni="Bratr Jana, ~/Downloads/kniha")
pripad("boční příbuzný s cestou: upozornění", rc == 0 and f"osoby.py boční příbuzný Josef Novák: {HLASKA} (~/)" in out, out)

rc, out = kontrola(domy="OBEC = dict(nazev='Holice')\nD = {'12': dict(note='opsáno z tools/x', drzitele=["
                        "dict(n='Jan Novák', note='podle zaznamy.json')])}\n")
pripad("poznámka domu a držitele: upozornění u obou",
       f"domy.py dům 12: {HLASKA} (tools/)" in out and f"domy.py dům 12 drzitele Jan Novák: {HLASKA} (zaznamy.json)" in out, out)

rc, out = kontrola({"zajimavosti.md": "Nadace data/ ne, ale metadata/ a soubor.txt ano.\n"})
pripad("„metadata/“ ani „.txt“ nejsou stopa; „data/“ samo ano",
       f"zajimavosti.md: {HLASKA} (data/)" in out, out)

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
