#!/usr/bin/env python3
"""Rámeček zvýraznění – které místo výřezu čteme (data/zvyrazneni.json).

Původ: volba --vyrez převzata z vzoha/dejiny-domu-skill (skills/dejiny-domu/tools/ramecek.py), commit bda6028;
volba --stranka (oblast zapamatovaná vyrez.py) z sarsonj/rodokmen-skill PR #89 (upstream #37), commit efdb929.

Použití:
  ramecek.py <klic> x0,y0,x1,y1 [x0,y0,x1,y1 ...] [--pozn "poznámka"]
      souřadnice jsou zlomky šířky a výšky obrázku VÝŘEZU vyrezy/<klic>.jpg (0..1) – ne celé stránky!
      0,0,1,1 = celý výřez; 0,0.5,1,1 = jeho dolní polovina.
  ramecek.py <klic> --stranka x0,y0,x1,y1 [...] [--vyrez a0,b0,a1,b1] [--pozn "poznámka"]
      souřadnice jsou zlomky CELÉ STRÁNKY (jako u vyrez.py a overit.py); nástroj je přepočte na výřez podle oblasti,
      kterou si zapamatoval vyrez.py (pracovni/vyrezy_oblasti.json). Chybí-li tam (výřez ze starší verze), zadej ji:
      --vyrez a0,b0,a1,b1 se stejnými čísly, jaká dostal vyrez.py (--vyrez samo --stranka zahrnuje).
      Zapíše rámeček a vytvoří kontrolní obrázek pracovni/ramecek_<klic>.jpg – VŽDY si ho prohlédněte,
      jestli rámeček opravdu obepíná celý čtený zápis (jméno, data, rodiče, poznámky na okraji).
  ramecek.py <klic> --nahled      jen znovu vytvoří kontrolní obrázek
"""
import glob, json, os, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "zvyrazneni.json")


def magick():
    """Cesta k ImageMagicku; když chybí, skončí hned (před stahováním) srozumitelnou hláškou."""
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # ImageMagick 6 bez magick; na Windows je convert.exe jiný program
    if not m:
        sys.exit("Chybí ImageMagick (příkaz magick). Nainstaluj ho (macOS: brew install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick a restart Claude Code) a spusť nástroj znovu.")
    return m


def preview(key, boxes):
    MAGICK = magick()
    src = os.path.join(ROOT, "vyrezy", key + ".jpg")
    out = os.path.join(ROOT, "pracovni", f"ramecek_{key}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    w, h = (int(v) for v in subprocess.run([MAGICK, src + "[0]", "-format", "%w %h", "info:"],
                                            capture_output=True, text=True, check=True).stdout.split())
    cmd = [MAGICK, src, "-fill", "none", "-stroke", "#d7302a", "-strokewidth", str(max(3, w // 400))]
    for x0, y0, x1, y1 in boxes:
        cmd += ["-draw", f"rectangle {x0 * w:.0f},{y0 * h:.0f},{x1 * w:.0f},{y1 * h:.0f}"]
    subprocess.run(cmd + [out], check=True)
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    key = sys.argv[1]
    magick()   # bez ImageMagicku skončit dřív, než se rámeček zapíše
    if not os.path.exists(os.path.join(ROOT, "vyrezy", key + ".jpg")):   # rámeček se kreslí do výřezu – nejdřív výřez
        sys.exit(f"Chybí výřez vyrezy/{key}.jpg – nejdřív ho udělej (tools/vyrez.py), pak rámeček. Nic jsem nezapsal.")
    data = json.load(open(PATH, encoding="utf-8-sig")) if os.path.exists(PATH) else {}
    if sys.argv[2] == "--nahled":
        print(preview(key, data.get(key, {}).get("boxes", [])))
        return
    args, note = sys.argv[2:], ""
    if "--pozn" in args:
        i = args.index("--pozn")
        if i + 1 >= len(args):
            sys.exit('--pozn potřebuje text, např. --pozn "okraj vpravo nečitelný"')
        note = args[i + 1]
        args = args[:i] + args[i + 2:]
    stranka = "--stranka" in args
    args = [a for a in args if a != "--stranka"]
    crop = None
    try:
        if "--vyrez" in args:
            i = args.index("--vyrez")
            crop = [float(v) for v in args[i + 1].split(",")]
            args = args[:i] + args[i + 2:]
            if len(crop) != 4 or not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1):
                sys.exit(f"Špatná oblast výřezu {crop}: musí být a0,b0,a1,b1 v rozsahu 0..1")
        boxes = [[float(v) for v in a.split(",")] for a in args]
    except (ValueError, IndexError):
        sys.exit(f"Rámečky musí být čísla x0,y0,x1,y1 (zlomky 0..1, desetinná tečka), ne {' '.join(args)}")
    if not boxes:
        sys.exit(__doc__)
    if stranka and not crop:
        crop = zapamatovana_oblast(key)
    if crop:   # souřadnice stránky → souřadnice výřezu
        a0, b0, a1, b1 = crop
        conv = lambda v, lo, hi: min(1.0, max(0.0, (v - lo) / (hi - lo)))
        boxes = [[conv(b[0], a0, a1), conv(b[1], b0, b1), conv(b[2], a0, a1), conv(b[3], b0, b1)] if len(b) == 4 else b
                 for b in boxes]
    boxes = [[round(v, 3) for v in b] for b in boxes]
    for b in boxes:
        if len(b) != 4 or not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
            sys.exit(f"Špatný rámeček {b}: musí být x0,y0,x1,y1 v rozsahu 0..1 a x0<x1, y0<y1")
    data[key] = dict(boxes=boxes, status="ok", note=note)
    json.dump(data, open(PATH, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("zapsáno; zkontrolujte:", preview(key, boxes))
    if not crop:
        print(f"(souřadnice byly brány jako zlomky výřezu vyrezy/{key}.jpg; měl-li jsi je na celé stránce, "
              "zopakuj příkaz s --stranka)")


def zapamatovana_oblast(key):
    """Oblast výřezu na stránce, kterou zapsal vyrez.py; když chybí, skončí s radou (--vyrez)."""
    path = os.path.join(ROOT, "pracovni", "vyrezy_oblasti.json")
    try:
        b = json.load(open(path, encoding="utf-8"))[key]
        if len(b) == 4 and 0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1:
            return [float(v) for v in b]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    sys.exit(f"Nevím, z které části stránky je výřez {key} (vyrez.py ho dělal před verzí, která si to pamatuje). "
             "Zadej ji: --vyrez a0,b0,a1,b1 se stejnými čísly, jaká dostal vyrez.py – nebo výřez udělej znovu. Nic jsem nezapsal.")


if __name__ == "__main__":
    main()
