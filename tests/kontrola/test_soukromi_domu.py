"""Test upozornění SOUKROMÍ u obyvatel domů v tools/kontrola.py: obyvatel narozený v posledních ~100 letech s údaji
(`f`) je možná žijící. Kdo zemřel před 30+ lety a narození uvedené nemá, se nehlásí (úmrtní zápis je po 30 letech
veřejný). Převzato z upstreamu vzoha/dejiny-domu-skill (eb7e19c).

Z kořene repozitáře, testovaná kontrola je argument:
  python3 -I tests/kontrola/test_soukromi_domu.py shared/tools/kontrola.py
  (Windows: python -I -X utf8 …)
Roky se počítají od dnešního, aby test nezastaral. Nic nestahuje, jen standardní knihovna.
"""
import datetime, os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []
DNES = datetime.date.today().year
HLASKA = "SOUKROMÍ (dům 12, Jan Novák)"


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kontrola(obyvatel):
    """Projekt jen s domem (bez osoby.py) a jedním obyvatelem; vrátí (návratový kód, výstup kontrola.py)."""
    tmp = tempfile.mkdtemp(prefix="kontrola_soukromi_")
    try:
        zapis(os.path.join(tmp, "data", "domy.py"),
              f"OBEC = dict(nazev='Lhota')\nD = {{'12': dict(lat=50.0, lon=15.0, obyvatele=[{obyvatel!r}])}}\n")
        os.makedirs(os.path.join(tmp, "tools"))
        shutil.copy(KONTROLA, os.path.join(tmp, "tools", "kontrola.py"))
        p = subprocess.run([*PY, "tools/kontrola.py"], cwd=tmp, capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pripad(popis, obyvatel, hlasit):
    rc, out = kontrola(dict(n="Jan Novák", st="doc", **obyvatel))
    ok = (HLASKA in out) == hlasit and "Traceback" not in out
    VYSLEDKY.append(ok)
    print(("  [OK] " if ok else "  [CHYBA] ") + popis + ("" if ok else "\n" + out))


pripad("narozen před 50 lety s údaji: hlásí", dict(y=str(DNES - 50), f=[f"* {DNES - 50} Lhota 12"]), True)
pripad("narozen před 50 lety bez údajů (jen jméno a rok): nehlásí", dict(y=str(DNES - 50)), False)
pripad("narozen před 120 lety: nehlásí", dict(f=[f"* {DNES - 120} Lhota 12", "rolník"]), False)
pripad("bez narození, zemřel před 40 lety: nehlásí (úmrtní zápis je veřejný)",
       dict(y=str(DNES - 70), f=[f"† {DNES - 40} Lhota 12"]), False)
pripad("bez narození, zemřel před 10 lety: hlásí", dict(y=str(DNES - 70), f=[f"† {DNES - 10} Lhota 12"]), True)
pripad("narozen před 80 lety a zemřel před 40 lety: hlásí (narození rozhoduje)",
       dict(f=[f"* {DNES - 80} Lhota 12", f"† {DNES - 40} Lhota 12"]), True)
pripad("narozen před 120 lety, v y pozdější rok bydlení: nehlásí (rozhoduje „*“)",
       dict(y=f"{DNES - 60}–{DNES - 50}", f=[f"* {DNES - 120} Lhota", "výměnkář"]), False)

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
