"""Test rozměrů a překryvu polovin v overit.py (sarsonj/rodokmen-skill PR #89, upstream #37).

Z kořene repozitáře:
  python3 -I tests/vyrez/test_overit_rozmery.py shared/tools
Vymyšlený snímek 4000 × 3000 px; nic nestahuje, potřebuje ImageMagick (magick).
Ověřuje: každá polovina se vejde do 1900 × 1900 (úzký vysoký pruh se nenafoukne), malý výřez se zvětší,
poloviny se překrývají o 8 % oblasti, tři argumenty s --kontrast vypíšou nápovědu místo pádu.
"""
import glob, os, shutil, subprocess, sys, tempfile

TOOLS = os.path.abspath(sys.argv[1])
MAGICK = shutil.which("magick") or next(iter(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe")), None) or "convert"
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:800]}", flush=True)


def rozmer(f):
    return tuple(map(int, subprocess.run([MAGICK, f, "-format", "%w %h", "info:"], capture_output=True, text=True,
                                         check=True).stdout.split()))


d = tempfile.mkdtemp()
try:
    snimek = os.path.join(d, "s.jpg")
    subprocess.run([MAGICK, "-size", "4000x3000", "xc:white", snimek], check=True)

    def run(*a):
        r = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "overit.py"), *a], cwd=d,
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
        return r.returncode, r.stdout + r.stderr

    # úzký vysoký pruh 400 × 3000 px, dělený vodorovně: poloviny ~400 × 1620 → zvětšit do 1900 × 1900 = výška 1900
    rc, out = run(snimek, "0.45,0,0.55,1", os.path.join(d, "pruh"), "v")
    r0, r1 = (rozmer(os.path.join(d, f"pruh_{i}.jpg")) for i in (0, 1)) if rc == 0 else ((0, 0), (0, 0))
    check("úzký pruh: polovina se vejde do 1900 × 1900", rc == 0 and max(r0) == 1900 and r0[0] < 1900 and r1 == r0, (rc, out, r0, r1))
    # překryv: výška poloviny = (0,5 + 0,04) × 3000 = 1620 px → poměr 400 : 1620
    check("překryv 8 % oblasti (výška poloviny 54 % pruhu)", rc == 0 and abs(r0[0] / r0[1] - 400 / 1620) < 0.01, r0)

    # malý výřez 200 × 150 px, dělený svisle: poloviny ~108 × 150 → zvětšit, výška 1900
    rc, out = run(snimek, "0.1,0.1,0.15,0.15", os.path.join(d, "maly"))
    r0 = rozmer(os.path.join(d, "maly_0.jpg")) if rc == 0 else (0, 0)
    check("malý výřez se zvětší ke čtení", rc == 0 and max(r0) == 1900, (rc, out, r0))

    rc, out = run(snimek, "0.1,0.1,0.5,0.5", "--kontrast")
    check("tři argumenty s --kontrast: nápověda, ne traceback", rc != 0 and "Použití" in out and "Traceback" not in out, out)
    rc, out = run(snimek, "10,10,500,500", os.path.join(d, "px"))
    check("pixely místo zlomků: srozumitelná chyba", rc != 0 and "ne pixely" in out, out)
finally:
    shutil.rmtree(d, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
