"""Test kontroly odkazů svazků v tools/kontrola.py: dva svazky se stejným odkazem na konkrétní knihu (UUID nebo dlouhé
číslo) jsou upozornění, úvodní stránka portálu společná víc svazkům ne; nebezpečný odkaz svazku je chyba (jde na web).
Převzato z upstreamu vzoha/dejiny-domu-skill (eb7e19c).

Z kořene repozitáře, testovaná kontrola je argument (platnost.py se bere ze stejné složky):
  python3 -I tests/kontrola/test_svazky_odkaz.py shared/tools/kontrola.py
  (Windows: python -I -X utf8 …)
Nic nestahuje, jen standardní knihovna.
"""
import json, os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
PLATNOST = os.path.join(os.path.dirname(KONTROLA), "platnost.py")
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []
APU = "https://aron.vychodoceskearchivy.cz/apu/1a0b2337-1111-2222-3333-444455556666"


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kontrola(svazky, s_platnosti=True):
    """Postaví projekt se svazky a vrátí (návratový kód, výstup kontrola.py)."""
    tmp = tempfile.mkdtemp(prefix="kontrola_svazky_")
    try:
        zapis(os.path.join(tmp, "data", "osoby.py"), "P = {1: dict(n='Jan Novák', st='fam')}\n")
        zapis(os.path.join(tmp, "data", "svazky.json"), json.dumps(svazky, ensure_ascii=False))
        os.makedirs(os.path.join(tmp, "tools"))
        shutil.copy(KONTROLA, os.path.join(tmp, "tools", "kontrola.py"))
        if s_platnosti:
            shutil.copy(PLATNOST, os.path.join(tmp, "tools", "platnost.py"))
        r = subprocess.run(PY + [os.path.join(tmp, "tools", "kontrola.py")], capture_output=True, text=True,
                           encoding="utf-8")
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pripad(popis, ok, vystup):
    VYSLEDKY.append(ok)
    print(("  [OK] " if ok else "  [CHYBA] ") + popis + ("" if ok else "\n" + vystup))


def sv(url):
    return {"archiv": "SOA Zámrsk", "portal": "ARON", "svazek": "N Holice", "url": url}


HLASKA = "je to opravdu jedna kniha?"

rc, out = kontrola({"a": sv(APU), "b": sv(APU + "/")})
pripad("dva svazky se stejným odkazem na knihu (i s lomítkem na konci): upozornění, ne chyba",
       rc == 0 and f"svazky a, b mají stejný odkaz {APU} – {HLASKA}" in out, out)

rc, out = kontrola({"a": sv("https://aron.vychodoceskearchivy.cz"), "b": sv("https://aron.vychodoceskearchivy.cz/")})
pripad("úvodní stránka portálu u víc svazků: bez upozornění", rc == 0 and HLASKA not in out, out)

rc, out = kontrola({"a": sv(APU), "b": sv(APU.replace("6666", "7777"))})
pripad("různé knihy: bez upozornění", rc == 0 and HLASKA not in out, out)

rc, out = kontrola({"a": sv("https://www.portafontium.eu/iipimage/30010012"),
                    "b": sv("https://www.portafontium.eu/iipimage/30010012")})
pripad("stejné dlouhé číslo knihy: upozornění", rc == 0 and HLASKA in out, out)

rc, out = kontrola({"a": sv("javascript:alert(1)")})
pripad("nebezpečný odkaz svazku: chyba", rc == 1 and "CHYBA: svazek a: url:" in out, out)

rc, out = kontrola({"a": {"archiv": "rodinný archiv", "svazek": "Křestní list"}})
pripad("svazek bez url: nic", rc == 0 and "svazek a" not in out and HLASKA not in out, out)

rc, out = kontrola({"a": sv("javascript:alert(1)")}, s_platnosti=False)
pripad("bez platnost.py vedle kontroly: odkaz se neposuzuje, kontrola nespadne", rc == 0 and "Traceback" not in out, out)

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
