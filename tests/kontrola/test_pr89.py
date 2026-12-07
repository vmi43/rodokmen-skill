"""Test kontrol v tools/kontrola.py převzatých z sarsonj/rodokmen-skill, PR #89: dítě předka zapsané jako jeho
sourozenec v SIDE, přepis bez „orig“ nebo „cs“, svazek bez „portal“ (doklad od rodiny) nehlásí chybějící odkaz.

Z kořene repozitáře, testovaná kontrola je argument:
  python3 -I tests/kontrola/test_pr89.py shared/tools/kontrola.py
Nic nestahuje, jen standardní knihovna.
"""
import json, os, shutil, subprocess, sys, tempfile

KONTROLA = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []
OSOBY = "P = {1: dict(n='Petr Novák', st='fam'), 2: dict(n='Jan Novák', st='doc', r=['n1']), 3: dict(n='Anna Nováková', st='doc')}\n"
ZAZNAM = {"klic": "n1", "druh": "N", "datum": "1900", "nazev": "Narození", "shrnuti": "x", "svazek": "rodina"}


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def kontrola(side="", prepisy=None, svazky=None, zaznam=ZAZNAM):
    tmp = tempfile.mkdtemp(prefix="kontrola_pr89_")
    try:
        zapis(os.path.join(tmp, "data", "osoby.py"), OSOBY + f"SIDE = {side or '[]'}\n")
        zapis(os.path.join(tmp, "data", "zaznamy.json"), json.dumps([zaznam], ensure_ascii=False))
        zapis(os.path.join(tmp, "data", "svazky.json"), json.dumps(svazky or {"rodina": {"svazek": "Rodný list"}}, ensure_ascii=False))
        zapis(os.path.join(tmp, "data", "prepisy.json"), json.dumps(prepisy or {"n1": {"orig": "a", "cs": "b"}}, ensure_ascii=False))
        os.makedirs(os.path.join(tmp, "tools"))
        shutil.copy(KONTROLA, os.path.join(tmp, "tools", "kontrola.py"))
        r = subprocess.run(PY + [os.path.join(tmp, "tools", "kontrola.py")], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pripad(popis, ok, vystup):
    VYSLEDKY.append(ok)
    print(("  [OK] " if ok else "  [CHYBA] ") + popis + ("" if ok else "\n" + vystup))


rc, out = kontrola("[dict(k=2, n='Josef Novák', t='Syn Jana Nováka, narozen 1880.')]")
pripad("SIDE k=2 s textem „Syn Jana“ (Jan = osoba 2): upozornění, že patří ke k=1 (výchozí osoba)",
       rc == 0 and "zní jako dítě předka 2" in out and "patří ke k=1 (výchozí osoba)" in out, out)
rc, out = kontrola("[dict(k=3, n='Marie Nováková', t='Dcera Anny, provdaná do Lhoty.')]")
pripad("2. pád ženského jména (Anna → Anny) se pozná", "zní jako dítě předka 3" in out, out)
rc, out = kontrola("[dict(k=2, n='Josef Novák', t='Bratr, syn Václava Nováka.')]")
pripad("sourozenec předka („syn Václava“, předek je Jan): bez upozornění", "zní jako dítě" not in out, out)

rc, out = kontrola(prepisy={"n1": {"orig": "", "cs": "b"}})
pripad("přepis bez „orig“: upozornění", rc == 0 and "chybí přepis originálu („orig“)" in out, out)
rc, out = kontrola(prepisy={"n1": {"preklad": "b", "orig": "a"}})
pripad("přepis s „preklad“ místo „cs“: neznámý klíč i chybějící překlad",
       "neznámý klíč preklad" in out and "chybí překlad („cs“)" in out, out)

rc, out = kontrola()
pripad("svazek bez „portal“ (doklad od rodiny): chybějící odkaz se nehlásí", "chybí odkaz na snímek" not in out, out)
rc, out = kontrola(svazky={"rodina": {"svazek": "N 1900", "portal": "ARON"}})
pripad("svazek s portálem bez url a zápis bez odkazu: hlásí se", "chybí odkaz na snímek" in out, out)

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
