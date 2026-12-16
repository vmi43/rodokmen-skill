"""Test of `npm run uklid` (shared/template/web/scripts/uklid.mjs): removes dist/ and exported images in public/.

From the repository root, the `shared` folder is the argument:
  python3 -I tests/web/test_uklid.py shared
Needs only node; each case builds its own temporary project (web/scripts/uklid.mjs, web/public, vyrezy/, zdroje/).
Origin: TestUklid in dejiny-domu-skill (eb7e19c), rewritten for this repository's test style.
"""
import json, os, shutil, subprocess, sys, tempfile

SHARED = os.path.abspath(sys.argv[1])
WEB = os.path.join(SHARED, "template", "web")
JPEG = b"\xff\xd8\xff\xe0" + b"\0" * 60
VYSLEDKY = []


def check(nazev, ok, detail=""):
    VYSLEDKY.append(ok)
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f" – {detail}"))


class Projekt:
    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="uklid_")
        skript = os.path.join(WEB, "scripts", "uklid.mjs")
        if os.path.exists(skript):
            os.makedirs(self.p("web", "scripts"))
            shutil.copy(skript, self.p("web", "scripts", "uklid.mjs"))
        self.soubor("web", "dist", "index.html", obsah=b"<html>")
        for sub, zdroj in (("img", "vyrezy"), ("zdroje", "zdroje")):
            self.soubor("web", "public", sub, "a.jpg")
            self.soubor(zdroj, "a.jpg")
        self.soubor("web", "public", "prihlaseni.html", obsah=b"<html>")

    def p(self, *c):
        return os.path.join(self.root, *c)

    def je(self, *c):
        return os.path.exists(self.p(*c))

    def soubor(self, *c, obsah=JPEG):
        os.makedirs(os.path.dirname(self.p(*c)), exist_ok=True)
        with open(self.p(*c), "wb") as f:
            f.write(obsah)

    def uklid(self):
        r = subprocess.run(["node", self.p("web", "scripts", "uklid.mjs")], capture_output=True, text=True,
                           encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def konec(self):
        shutil.rmtree(self.root, ignore_errors=True)


t = Projekt()
rc, out = t.uklid()
check("smaže dist/ i obrázky v public/img a public/zdroje", rc == 0 and not t.je("web", "dist")
      and not t.je("web", "public", "img") and not t.je("web", "public", "zdroje"), out)
check("prihlaseni.html a originály zůstanou", t.je("web", "public", "prihlaseni.html") and t.je("vyrezy", "a.jpg")
      and t.je("zdroje", "a.jpg"), out)
t.konec()

t = Projekt()
t.soubor("web", "public", "img", "logo.png", obsah=b"png")
rc, out = t.uklid()
check("vlastní soubor v public/ zůstane", rc == 0 and t.je("web", "public", "img", "logo.png")
      and not t.je("web", "public", "img", "a.jpg"), out)
t.konec()

t = Projekt()
os.remove(t.p("zdroje", "a.jpg"))   # např. nepřipojený disk
rc, out = t.uklid()
check("chybí originál: obrázky zůstanou, dist/ se smaže a hláška ho jmenuje",
      rc == 0 and "zdroje/a.jpg" in out and not t.je("web", "dist") and t.je("web", "public", "img", "a.jpg")
      and t.je("web", "public", "zdroje", "a.jpg"), out)
t.konec()

t = Projekt()
shutil.rmtree(t.p("web", "dist"))
shutil.rmtree(t.p("web", "public", "img"))
shutil.rmtree(t.p("web", "public", "zdroje"))
rc, out = t.uklid()
check("na uklizeném webu projde bez chyby", rc == 0, out)
t.konec()

with open(os.path.join(WEB, "package.json"), encoding="utf-8") as f:
    check("skript je v package.json", json.load(f)["scripts"].get("uklid") == "node scripts/uklid.mjs")

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} prošlo")
sys.exit(0 if all(VYSLEDKY) else 1)
