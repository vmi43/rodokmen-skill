"""Test předgenerovaných vějířů rodičů a prarodičů (export_web.py → web/public/vejir/<číslo>.svg).

Z kořene repozitáře, složka `shared` je argument:
  python3 -I tests/web/test_export_vejire.py shared
Založí ukázkový projekt (novy_projekt.py --ukazka) a spustí export_web.py. Nic nestahuje a nespouští npm.
"""
import json, os, shutil, subprocess, sys, tempfile

SHARED = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
chyby = []


def over(podminka, popis):
    print(("OK   " if podminka else "CHYBA ") + popis)
    if not podminka:
        chyby.append(popis)


tmp = tempfile.mkdtemp(prefix="vejire-")
try:
    proj = os.path.join(tmp, "projekt")
    subprocess.run(PY + [os.path.join(SHARED, "tools", "novy_projekt.py"), proj, "--ukazka"], check=True, capture_output=True)
    fan_dir = os.path.join(proj, "web", "public", "vejir")
    os.makedirs(fan_dir, exist_ok=True)
    open(os.path.join(fan_dir, "9.svg"), "w").close()          # pozůstatek dřívějšího exportu
    export = lambda: subprocess.run(PY + [os.path.join(proj, "tools", "export_web.py")], capture_output=True, text=True)

    r = export()
    over(r.returncode == 0, "export_web.py doběhl" + ("" if r.returncode == 0 else ": " + r.stderr[-300:]))
    soubory = sorted(os.listdir(fan_dir))
    over(soubory == [f"{k}.svg" for k in range(2, 8)], f"vějíře 2–7, starý 9.svg smazán ({soubory})")
    with open(os.path.join(proj, "web", "src", "generated", "fan_stredy.json"), encoding="utf-8") as f:
        stredy = json.load(f)
    over([s["k"] for s in stredy] == list(range(2, 8)), "fan_stredy.json má 2–7")
    over(stredy[0]["name"].endswith("(otec)") and stredy[5]["name"].endswith("(matčina matka)"), "popisky vztahu")
    with open(os.path.join(fan_dir, "4.svg"), encoding="utf-8") as f:
        svg4 = f.read()
    over('class="fan-links"' in svg4 and "/osoba/" in svg4, "vějíř 4 je klikací jako hlavní vějíř")

    # neznámá babička (7) vějíř nedostane
    osoby = os.path.join(proj, "data", "osoby.py")
    with open(osoby, "a", encoding="utf-8") as f:
        f.write('\nP[7] = dict(n="neznámá", st="unk", f=[])\n')
    r = export()
    over(r.returncode == 0 and not os.path.exists(os.path.join(fan_dir, "7.svg")), "neznámý předek vějíř nedostane a starý se smaže")
finally:
    shutil.rmtree(tmp)

print(f"\n{'Vše prošlo' if not chyby else f'{len(chyby)} chyb'}")
sys.exit(1 if chyby else 0)
