"""Test of [text](https://…) links in a timeline event's source (shared/template/web/src/lib/odkazy.js).

From the repository root, the `shared` folder is the argument:
  python3 -I tests/web/test_odkazy_casova_osa.py shared
Needs only node (no npm install, no Astro build): odkazy.js has no imports.
"""
import json, os, subprocess, sys

SHARED = os.path.abspath(sys.argv[1])
ODKAZY = os.path.join(SHARED, "template", "web", "src", "lib", "odkazy.js")
TIMELINE = os.path.join(SHARED, "template", "web", "src", "components", "Timeline.astro")
VYSLEDKY = []


def check(nazev, ok, detail=""):
    VYSLEDKY.append(ok)
    print(("OK   " if ok else "CHYBA ") + nazev + ("" if ok else f" – {detail}"))


def kusy(text):
    """odkazyVTextu(text) from odkazy.js via node; returns parsed pieces or the error text."""
    if not os.path.exists(ODKAZY):
        return f"chybí {ODKAZY}"
    kod = (f"const m = await import({json.dumps('file://' + ODKAZY)});"
           f"console.log(JSON.stringify(m.odkazyVTextu({json.dumps(text)})));")
    p = subprocess.run(["node", "--input-type=module", "-e", kod], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 else p.stderr.strip()


v = kusy("Vlastivěda okresu, 1899, s. 389")
check("text bez odkazu zůstane jedním kusem", v == [{"text": "Vlastivěda okresu, 1899, s. 389"}], v)

v = kusy("[Vlastivěda, s. 389](https://example.org/kniha?s=389)")
check("celý zdroj jako odkaz", v == [{"text": "Vlastivěda, s. 389", "href": "https://example.org/kniha?s=389"}], v)

v = kusy("viz [kronika](http://a.example/k) a [článek](https://b.example/c), s. 12")
check("dva odkazy uprostřed textu, text kolem zůstane",
      v == [{"text": "viz "}, {"text": "kronika", "href": "http://a.example/k"}, {"text": " a "},
            {"text": "článek", "href": "https://b.example/c"}, {"text": ", s. 12"}], v)

for nazev, text in [("javascript:", "[klik](javascript:alert(1))"), ("data:", "[x](data:text/html,<b>)"),
                    ("relativní adresa", "[zápis](/zdroj/k1)"), ("mezera v adrese", "[x](https://a.example/ b)")]:
    v = kusy(text)
    check(f"{nazev} není odkaz, zůstane doslova", v == [{"text": text}], v)

v = kusy("")
check("prázdný zdroj nedá žádný kus", v == [], v)

t = open(TIMELINE, encoding="utf-8").read() if os.path.exists(TIMELINE) else ""
check("Timeline.astro zdroj skládá přes odkazyVTextu",
      "from '../lib/odkazy.js'" in t and "odkazyVTextu(e.source)" in t and 'rel="noopener"' in t)

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} kontrol prošlo")
sys.exit(0 if all(VYSLEDKY) else 1)
