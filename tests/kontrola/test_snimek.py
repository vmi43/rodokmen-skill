"""Test upozornění na zápis bez čísla snímku v tools/kontrola.py: zápis se svazkem a bez pole `snimek` se ve svazku
znovu nenajde. Je to jen upozornění (kontrola projde). Převzato z upstreamu vzoha/dejiny-domu-skill (eb7e19c).

Z kořene repozitáře, testovaná kontrola je argument:
  python3 -I tests/kontrola/test_snimek.py shared/tools/kontrola.py
  (Windows: python -I -X utf8 …)
Nic nestahuje, jen standardní knihovna.
"""
import json, os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []
SVAZKY = {"1a0b2337": {"archiv": "SOA", "portal": "ARON", "svazek": "N Holice", "url": "https://example.org/apu/1a0b2337"},
          "rodina": {"archiv": "rodinný archiv", "svazek": "Křestní list"}}


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kontrola(zaznamy):
    """Postaví projekt se zápisy a vrátí (návratový kód, výstup kontrola.py)."""
    tmp = tempfile.mkdtemp(prefix="kontrola_snimek_")
    try:
        zapis(os.path.join(tmp, "data", "osoby.py"),
              "P = {1: dict(n='Jan Novák', st='doc', r=[%s])}\n" % ", ".join(repr(z["klic"]) for z in zaznamy))
        zapis(os.path.join(tmp, "data", "svazky.json"), json.dumps(SVAZKY, ensure_ascii=False))
        zapis(os.path.join(tmp, "data", "zaznamy.json"), json.dumps(zaznamy, ensure_ascii=False))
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


def zaznam(klic, **pole):
    return dict(klic=klic, druh="N", datum="1890", nazev="Křest", shrnuti="Křest Jana.", **pole)


HLASKA = "chybí číslo snímku (pole 'snimek')"

rc, out = kontrola([zaznam("s_cislem", svazek="1a0b2337", snimek=57)])
pripad("zápis se svazkem a snímkem: bez upozornění", rc == 0 and HLASKA not in out, out)

rc, out = kontrola([zaznam("bez_cisla", svazek="1a0b2337")])
pripad("zápis se svazkem z portálu bez snímku: upozornění, ne chyba",
       rc == 0 and f"zápis bez_cisla: {HLASKA}" in out, out)

rc, out = kontrola([zaznam("rodinny", svazek="rodina")])
pripad("zápis se svazkem bez portálu (doklad od rodiny) bez snímku: upozornění taky (rozhodnutí 2026-12-11)",
       rc == 0 and f"zápis rodinny: {HLASKA}" in out, out)

rc, out = kontrola([zaznam("bez_svazku")])
pripad("zápis bez svazku: číslo snímku se nehlásí", rc == 0 and HLASKA not in out, out)

rc, out = kontrola([zaznam("ukazkovy", svazek="1a0b2337", ukazka=True)])
pripad("vymyšlený zápis ukázky (ukazka: true): nehlásí se", rc == 0 and HLASKA not in out, out)

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
