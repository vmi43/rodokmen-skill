#!/usr/bin/env python3
"""Ověření čtení (např. po pomocníkovi): výřez zápisu rozdělený na dvě poloviny, každá nejvýš 1900 × 1900 px.

Použití:
  overit.py <snímek.jpg> x0,y0,x1,y1 <prefix> [v] [--kontrast | --vylepsit]
      x0..y1      oblast zápisu jako zlomky šířky a výšky snímku (0..1), ne pixely
      v           dělit vodorovně (horní a dolní polovina); bez něj levá a pravá
      --kontrast  vybledlý zápis: šedá škála, papír vybělit a písmo ztmavit (jen ke čtení)
      --vylepsit  vybledlý nebo tmavý, nerovnoměrně osvětlený snímek: šedá, místní vyrovnání kontrastu (CLAHE),
                  posun úrovní a doostření (jen ke čtení); oba přepínače spolu nejdou – zkus každý zvlášť
Uloží <prefix>_0.jpg a <prefix>_1.jpg; poloviny se překrývají o 8 % oblasti, aby slovo na hraně nebylo rozseknuté.
Potřebuje ImageMagick (příkaz magick).

Původ: výstup do čtverce 1900 × 1900 a překryv 8 % oblasti převzaty z sarsonj/rodokmen-skill PR #89 (upstream #37),
commit efdb929; recepty --kontrast a --vylepsit jsou ve vyrez.py (jediné místo).
"""
import glob, os, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I nepřidá složku skriptu sama
from vyrez import uprava_z_argumentu   # noqa: E402 – recepty úprav obrazu jsou jen ve vyrez.py

PREKRYV = 0.08   # podíl oblasti, o který se poloviny překrývají


def magick():
    """Cesta k ImageMagicku; když chybí, skončí hned srozumitelnou hláškou."""
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # ImageMagick 6 bez magick; na Windows je convert.exe jiný program
    if not m:
        sys.exit("Chybí ImageMagick (příkaz magick). Nainstaluj ho (macOS: brew install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick a restart Claude Code) a spusť nástroj znovu.")
    return m


def main():
    args = [a for a in sys.argv[1:] if a not in ("--kontrast", "--vylepsit")]
    if len(args) < 3 or args[0] in ("-h", "--help"):   # nápověda místo pádu
        sys.exit(__doc__.strip())
    m = magick()
    uprava, args = uprava_z_argumentu(sys.argv[1:], m)
    f, box, pre = args[:3]
    vodorovne = len(args) > 3 and args[3] == "v"
    try:
        x0, y0, x1, y1 = map(float, box.split(","))
    except ValueError:
        sys.exit(f"Oblast {box} má být x0,y0,x1,y1 – čtyři zlomky 0..1 oddělené čárkou.")
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        sys.exit(f"Oblast {box} musí být zlomky 0..1 (x0 < x1, y0 < y1), ne pixely.")
    W, H = map(int, subprocess.run([m, f + "[0]", "-format", "%w %h", "info:"],
                                   capture_output=True, text=True, check=True).stdout.split())
    if vodorovne:
        ym, p = (y0 + y1) / 2, PREKRYV * (y1 - y0) / 2
        parts = [(x0, y0, x1, ym + p), (x0, ym - p, x1, y1)]
    else:
        xm, p = (x0 + x1) / 2, PREKRYV * (x1 - x0) / 2
        parts = [(x0, y0, xm + p, y1), (xm - p, y0, x1, y1)]
    os.makedirs(os.path.dirname(os.path.abspath(pre)), exist_ok=True)   # výstupní složka (pracovni/overeni/…) nemusí existovat
    for i, (a, b, c, d) in enumerate(parts):
        o = f"{pre}_{i}.jpg"
        crop = "%dx%d+%d+%d" % ((c - a) * W, (d - b) * H, a * W, b * H)
        # do čtverce 1900×1900: malý výřez se zvětší ke čtení, dlouhý úzký pruh se nenafoukne na 1900×7600
        subprocess.run([m, f, "-crop", crop, "+repage"] + uprava + ["-resize", "1900x1900", o], check=True)
        print(o)


if __name__ == "__main__":
    main()
