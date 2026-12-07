#!/usr/bin/env python3
"""Test cache.py z-chromu: složení snímku ZA Opava / AHMP z dlaždic v mezipaměti Chromu (formát „simple“).

Použití: python3 -I tests/brzda/test_z_chromu.py [cesta ke shared/tools]
Bez sítě: vyrobí falešnou mezipaměť Chromu s dlaždicemi Zoomify a ověří, že se snímek složí, že chybějící
dlaždice se ohlásí a že klíč v mezipaměti sedí. Potřebuje ImageMagick (magick).
"""
import os, shutil, subprocess, sys, tempfile

TOOLS = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "shared", "tools"))
sys.path.insert(0, TOOLS)
import cache  # noqa: E402

M = shutil.which("magick")
if not M:
    sys.exit("chybí ImageMagick (magick)")
ok = vse = 0


def over(nazev, podminka, info=""):
    global ok, vse
    vse += 1
    ok += bool(podminka)
    print(("[OK ] " if podminka else "[CHYBA] ") + nazev + ("" if podminka else f" – {info}"))


def zaznam(slozka, n, klic, data):
    """Soubor <hash>_0 ve formátu „simple“: magie, verze, délka klíče, hash, výplň, klíč, tělo, koncová magie."""
    b = (0xfcfb6d1ba7725c30).to_bytes(8, "little") + (5).to_bytes(4, "little") + len(klic).to_bytes(4, "little")
    b += bytes(8) + klic.encode() + data + (0xf4fa6f45970d41d8).to_bytes(8, "little") + bytes(16)
    open(os.path.join(slozka, f"{n:016x}_0"), "wb").write(b)


tmp = tempfile.mkdtemp(prefix="test_z_chromu_")
try:
    slozka = os.path.join(tmp, "Default", "Cache", "Cache_Data")
    os.makedirs(slozka)
    cache._slozky_prohlizece = lambda: [slozka]
    W, H = 600, 400                       # úrovně 0: 150×100, 1: 300×200, 2: 600×400 → poloviční = úroveň 1, 2×1 dlaždice
    L = len(cache.urovne(W, H)) - 2
    cesta = "https://digi-images.ahmp.cz/ximage/a/b/obr.jpg"
    for x, barva in ((0, "red"), (1, "blue")):
        dl = os.path.join(tmp, f"d{x}.jpg")
        subprocess.run([M, "-size", f"{256 if x == 0 else 44}x200", f"xc:{barva}", dl], check=True)
        if x == 0:   # druhou dlaždici zatím „nenačetl“
            zaznam(slozka, x, f"1/0/_dk_x {cesta}/TileGroup0/{L}-{x}-0.jpg", open(dl, "rb").read())
    out = os.path.join(tmp, "x.jpg")
    w, h, chybi, formaty = cache.sloz_z_prohlizece(cesta, W, H, out)
    over("chybějící dlaždice se ohlásí", chybi == [(1, 0)] and not os.path.exists(out), f"{chybi}")
    over("formát mezipaměti simple", formaty == {"simple"}, f"{formaty}")
    zaznam(slozka, 1, f"1/0/_dk_x {cesta}/TileGroup0/{L}-1-0.jpg", open(os.path.join(tmp, "d1.jpg"), "rb").read())
    w, h, chybi, _ = cache.sloz_z_prohlizece(cesta, W, H, out)
    r = subprocess.run([M, out, "-format", "%w %h", "info:"], capture_output=True, text=True).stdout.split()
    over("snímek složený v polovičním rozlišení", not chybi and (w, h) == (300, 200) and r == ["300", "200"], f"{w}×{h} {r} {chybi}")
    px = subprocess.run([M, out, "-format", "%[pixel:p{280,100}]", "info:"], capture_output=True, text=True).stdout
    over("druhá dlaždice je na svém místě", "blue" in px or "0,0,25" in px.replace(" ", ""), px)
    jiny = cache.dlazdice_z_prohlizece("https://digi-images.ahmp.cz/ximage/a/b/jiny.jpg")[0]
    over("cizí snímek se nepřimíchá", not jiny, f"{len(jiny)} dlaždic")
    over("klíč ZA Opava", cache.z_prohlizece("https://digi.archives.cz/da/showZoomifySeparate?imageNumberSeparate=1"
                                              "&myEntityUuid=e&myImageUuid=0A1B2C3D-0000-1111-2222-333344445555")
         == ("zaopava/0a1b2c3d000011112222333344445555.jpg", "images.archives.cz"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{ok} z {vse} testů prošlo")
sys.exit(0 if ok == vse else 1)
