"""Test exportu domů a obce do webu (shared/tools/export_web.py + domy_web.py, skill rodokmen:dum).

Z kořene repozitáře, složka `shared` je argument:
  python3 -I tests/web/test_export_domy.py shared
  (Windows: python -I -X utf8 …)
Každý případ si postaví vlastní dočasný projekt s vymyšlenými daty (tools/, šablonové soubory přihlášení, data/).
Nic nestahuje a nespouští npm, jen export_web.py a standardní knihovna.
"""
import json, os, shutil, subprocess, sys, tempfile

SHARED = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []

OSOBY = 'P = {1: {"n": "Jan Novák", "st": "doc", "r": ["z1"], "f": ["* 1900 Lhota 1"]}}\nSIDE = []\nLINES = {}\nSAME = {}\n'
DOMY = ('OBEC = dict(nazev="Lhota", lat=49.5, lon=14.4)\n'
        'OBEC_UDALOSTI = [dict(rok="1352", text="První zmínka", st="lit", r=["z1"])]\n'
        'D = {"1": dict(nazev="U Nováků", st="doc", lat=49.5, lon=14.4, cisla=[("od 1830", "čp. 1")],\n'
        '  drzitele=[dict(od="1800", do="1820", n="Jan Novák", st="doc", r=["z1"], os=1)],\n'
        '  obyvatele=[dict(n="Marie", y="1790–1850", st="fam")], pribeh=["Odstavec."])}\n'
        'ISSUES = [("Kdo postavil dům?", "Otevřené: neznámo")]\n')
ZAZNAMY = [{"klic": "z1", "druh": "G", "datum": "1800", "nazev": "Kniha", "shrnuti": "x"}]
JPEG = b"\xff\xd8\xff\xe0" + b"\0" * 60   # obsah nehraje roli, export jen kopíruje


def zapis(cesta, text, mod="w"):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, mod, **({"encoding": "utf-8", "newline": "\n"} if mod == "w" else {})) as f:
        f.write(text)


def export(domy=DOMY, osoby=OSOBY, zaznamy=ZAZNAMY, mapy=None, obrazky=(), web=None, pribehy=None, zdroje=(), dokumenty=None):
    """Vrátí (rc, výstup, složka site.json nebo None, složka projektu) – projekt se smaže až v `uklid`."""
    tmp = tempfile.mkdtemp(prefix="export_domy_")
    zapis(os.path.join(tmp, "data", "STAV.md"), "x")
    zapis(os.path.join(tmp, "data", "domy.py"), domy)
    if osoby is not None:
        zapis(os.path.join(tmp, "data", "osoby.py"), osoby)
    zapis(os.path.join(tmp, "data", "zaznamy.json"), json.dumps(zaznamy))
    zapis(os.path.join(tmp, "data", "web.json"), json.dumps(web or {"nazev": "Test", "prihlaseni": {"odpoved": "ano"}}))
    if mapy is not None:
        zapis(os.path.join(tmp, "data", "mapy.json"), json.dumps(mapy))
    if dokumenty is not None:
        zapis(os.path.join(tmp, "data", "dokumenty.json"), json.dumps(dokumenty))
    for nazev, text in (pribehy or {}).items():
        zapis(os.path.join(tmp, "data", nazev), text)
    for img in obrazky:
        zapis(os.path.join(tmp, "vyrezy", img + ".jpg"), JPEG, "wb")
    for img in zdroje:
        zapis(os.path.join(tmp, "zdroje", img + ".jpg"), JPEG, "wb")
    tmpl = os.path.join(SHARED, "template", "web")
    for rel in ("prihlaseni.sablona.html", "nginx.sablona.conf", os.path.join("netlify", "brana.sablona.js")):
        os.makedirs(os.path.dirname(os.path.join(tmp, "web", rel)), exist_ok=True)
        shutil.copy(os.path.join(tmpl, rel), os.path.join(tmp, "web", rel))
    shutil.copytree(os.path.join(SHARED, "tools"), os.path.join(tmp, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
    p = subprocess.run([*PY, "tools/export_web.py"], cwd=tmp, capture_output=True, text=True, encoding="utf-8")
    site = os.path.join(tmp, "web", "src", "data", "site.json")
    return p.returncode, p.stdout + p.stderr, (json.load(open(site, encoding="utf-8")) if os.path.exists(site) else None), tmp


def pripad(nazev, podminka, vysledek):
    rc, vystup, site, tmp = vysledek
    try:
        ok = bool(podminka(rc, vystup, site, tmp))
    except Exception as e:   # noqa: BLE001 – chybějící klíč v site.json = selhání případu, ne pád testu
        ok, vystup = False, f"{vystup}\n{type(e).__name__}: {e}"
    shutil.rmtree(tmp, ignore_errors=True)
    VYSLEDKY.append(ok)
    print(("OK  " if ok else "SELHÁNÍ ") + nazev)
    if not ok:
        print(f"    rc={rc}, výstup:\n" + "\n".join("    " + l for l in vystup.splitlines()))


pripad("projekt jen s domy (bez osoby.py) se vyexportuje",
       lambda rc, o, s, t: rc == 0 and list(s["houses"]) == ["1"] and s["mainHouse"] == "1" and s["village"]["name"] == "Lhota"
       and s["stats"]["houses"] == 1 and s["stats"]["owners"] == 1 and s["root"] is None and s["people"] == {},
       export(osoby=None))
pripad("události obce a zápisy se vážou na domy",
       lambda rc, o, s, t: s["village"]["events"][0]["records"] == ["z1"] and s["houses"]["1"]["records"] == ["z1"]
       and s["records"][0]["houses"] == ["1"] and s["records"][0]["village"] is True and s["records"][0]["kindName"].startswith("gruntovní"),
       export(osoby=None))
pripad("pole os se změní na adresu osoby (rodokmen i domy)",
       lambda rc, o, s, t: rc == 0 and s["houses"]["1"]["owners"][0]["person"] == "jan-novak"
       and s["houses"]["1"]["people"][0]["person"] is None and s["records"][0]["people"] == ["jan-novak"],
       export())
pripad("javascript: odkaz v zápisu zastaví export",
       lambda rc, o, s, t: rc != 0 and "CHYBA" in o and "javascript:" in o,
       export(zaznamy=[dict(ZAZNAMY[0], odkaz="javascript:alert(1)")]))
pripad("poloha jen s lat zastaví export",
       lambda rc, o, s, t: rc != 0 and "CHYBA" in o and "lon" in o,
       export(domy=DOMY.replace("lat=49.5, lon=14.4, cisla", "lat=49.5, cisla")))
pripad("klíč mapy s lomítkem zastaví export",
       lambda rc, o, s, t: rc != 0 and "CHYBA" in o and "bez lomítek" in o,
       export(mapy=[{"img": "../tajne", "nazev": "x"}]))
pripad("mapa a její obrázek jdou na web, jedna mapa není skupina",
       lambda rc, o, s, t: rc == 0 and s["maps"][0]["img"] == "mapa1" and s["mapGroups"] == {}
       and os.path.exists(os.path.join(t, "web", "public", "img", "mapa1.jpg")),
       export(mapy=[{"img": "mapa1", "rok": 1840, "nazev": "Stabilní katastr", "skupina": "lhota"}], obrazky=["mapa1"]))
pripad("web bez hesla nezveřejní obrázek archivu, který chce souhlas",
       lambda rc, o, s, t: rc == 0 and "bez souhlasu nedovoluje" in o and not os.path.exists(os.path.join(t, "web", "public", "img", "z1.jpg"))
       and s["records"][0]["img"] is False,
       export(zaznamy=[dict(ZAZNAMY[0], odkaz="https://digi.archives.cz/da/x")], obrazky=["z1"],
              web={"nazev": "Test", "prihlaseni": {"otevreny": True}}))
ARCHIV = [dict(ZAZNAMY[0], odkaz="https://digi.archives.cz/da/x")]
OTEVRENY = {"nazev": "Test", "prihlaseni": {"otevreny": True}}


def verejne(t, sub="img"):
    """Názvy souborů ve web/public/<sub> malými písmeny (na macOS je Z1.jpg a z1.jpg týž soubor)."""
    d = os.path.join(t, "web", "public", sub)
    return {f.casefold() for f in os.listdir(d)} if os.path.isdir(d) else set()


pripad("skrytý obrázek se nezveřejní, ani když se soubor jmenuje jinou velikostí písmen (Z1.jpg × klíč z1)",
       lambda rc, o, s, t: rc == 0 and "z1.jpg" not in verejne(t) and s["records"][0]["img"] is False,
       export(zaznamy=ARCHIV, obrazky=["Z1"], web=OTEVRENY))
pripad("skrytý obrázek se nezveřejní, ani když má jen celý snímek v zdroje/ (bez výřezu)",
       lambda rc, o, s, t: rc == 0 and "z1.jpg" not in verejne(t, "zdroje") and s["records"][0]["full"] is False,
       export(zaznamy=ARCHIV, zdroje=["z1"], web=OTEVRENY))
pripad("skrytý obrázek jako úvodní foto: web ho nezobrazí (jinak rozbitý obrázek)",
       lambda rc, o, s, t: rc == 0 and "foto" not in s["config"]["uvod"] and "foto_popis" not in s["config"]["uvod"]
       and s["config"]["uvod"]["text"] == "Úvod" and "z1.jpg" not in verejne(t),
       export(zaznamy=ARCHIV, obrazky=["z1"],
              web=dict(OTEVRENY, uvod={"text": "Úvod", "foto": "Z1", "foto_popis": "Kniha"})))
pripad("web s heslem obrázek zveřejní (za heslem to smí)",
       lambda rc, o, s, t: rc == 0 and os.path.exists(os.path.join(t, "web", "public", "img", "z1.jpg")) and s["records"][0]["img"] is True,
       export(zaznamy=[dict(ZAZNAMY[0], odkaz="https://digi.archives.cz/da/x")], obrazky=["z1"]))
pripad("odkaz /dum/x/, který nikam nevede, se ohlásí",
       lambda rc, o, s, t: rc == 0 and "nefunkční odkaz /dum/nikde/" in o,
       export(web={"nazev": "Test", "prihlaseni": {"odpoved": "ano"}, "uvod": {"text": "viz /dum/nikde/"}}))
PRIBEHY = {
    "pribeh_obec.md": "---\ntitle: Ves Lhota\nlead: 'Od založení.'\nporadi: 2\n---\nText.\n",
    "pribeh_cp1.md": "---\ntitle: Statek čp. 1\nporadi: 1\nobdobi: 1800–dnes\n---\n<!-- poznámka pro Clauda -->\nText o domu.\n",
}
pripad("další příběhy se vyexportují seřazené a bez poznámek pro Clauda",
       lambda rc, o, s, t: rc == 0 and [p["slug"] for p in s["config"]["dalsiPribehy"]] == ["cp1", "obec"]
       and s["config"]["dalsiPribehy"][0]["obdobi"] == "1800–dnes" and s["config"]["dalsiPribehy"][1]["lead"] == "Od založení."
       and s["config"]["maPribeh"] is True and s["config"]["maHlavniPribeh"] is False and "text" not in s["config"]["dalsiPribehy"][0]
       and "poznámka" not in open(os.path.join(t, "web", "src", "generated", "pribehy", "cp1.md"), encoding="utf-8").read(),
       export(pribehy=PRIBEHY))
pripad("bez příběhů není v nabídce příběh a seznam je prázdný",
       lambda rc, o, s, t: rc == 0 and s["config"]["dalsiPribehy"] == [] and s["config"]["maPribeh"] is False,
       export())
pripad("odkaz /dum/x/ v dalším příběhu se ohlásí",
       lambda rc, o, s, t: rc == 0 and "nefunkční odkaz /dum/nikde/ v pribeh_cp1.md" in o,
       export(pribehy={"pribeh_cp1.md": "---\ntitle: A\n---\nviz [dům](/dum/nikde/)\n"}))

DVA_DOMY = DOMY.replace('pribeh=["Odstavec."])}', 'pribeh=["Odstavec."]), "30": dict(nazev="Dolejší", st="doc")}')
for hodnota, cekam in ((False, None), ("", "1"), ("30", "30"), (30, "30")):
    pripad(f"hlavni_dum {json.dumps(hodnota)} → hlavní dům {cekam}",
           lambda rc, o, s, t, cekam=cekam: rc == 0 and list(s["houses"]) == ["1", "30"] and s["mainHouse"] == cekam,
           export(domy=DVA_DOMY, web={"nazev": "Test", "prihlaseni": {"odpoved": "ano"}, "hlavni_dum": hodnota}))

# verejne: false (pamětník souhlasil jen s webem pro rodinu) – upstream dejiny-domu-skill eb7e19c; s `hosting` viz test_novinky_hosting.py
FOTKY = [{"img": "Foto_soukroma", "popis": "Od pamětnice", "domy": ["1"], "verejne": False},
         {"img": "foto_verejna", "popis": "Pohlednice", "domy": ["1"], "verejne": True},
         {"img": "foto_bez", "popis": "Bez rozhodnutí", "domy": ["1"]}]
FOTKY_IMG = ["Foto_soukroma", "foto_verejna", "foto_bez"]


def doc_klice(s):
    return {d["img"] for d in s["docs"]}


for nazev, web, videt in (("za přihlášením je vidět", None, True),
                          ("na otevřeném webu se nezveřejní", OTEVRENY, False),
                          ("bez odpovědi (brána vypnutá) se nezveřejní", {"nazev": "Test"}, False)):
    pripad(f"fotka s verejne: false {nazev}",
           lambda rc, o, s, t, videt=videt: rc == 0 and ("Foto_soukroma" in doc_klice(s)) == videt
           and ("foto_soukroma.jpg" in verejne(t)) == videt and {"foto_verejna", "foto_bez"} <= doc_klice(s)
           and ("verejne: false se nezveřejní" in o) == (not videt),
           export(obrazky=FOTKY_IMG, dokumenty=FOTKY, web=web))
pripad("fotka s verejne: false se nezveřejní ani jako úvodní foto ani u zápisu se stejným klíčem",
       lambda rc, o, s, t: rc == 0 and "foto" not in s["config"]["uvod"] and s["records"][0]["img"] is False
       and "z1.jpg" not in verejne(t),
       export(obrazky=["z1"], dokumenty=[{"img": "Z1", "popis": "x", "verejne": False}],
              web=dict(OTEVRENY, uvod={"text": "Úvod", "foto": "z1"})))

# Údaje o snímku (autor, rok, zdroj, url, licence, licence_url) jdou do docs[] na webu všude, kde je fotka:
# přehled, dům, osoba. Prázdné se vynechají, špatný odkaz export vynechá s upozorněním (platnost.udaje_snimku).
UDAJE = [{"img": "foto_udaje", "popis": "Dům kolem 1935", "domy": ["1"], "osoby": [1], "autor": " Jan Novák ",
          "rok": "asi 1935", "zdroj": "album rodiny", "url": "https://example.org/a", "licence": "CC BY 4.0",
          "licence_url": "javascript:alert(1)"},
         {"img": "foto_hola", "popis": "Bez údajů", "domy": ["1"], "autor": "", "rok": None}]
CEKANE = {"author": "Jan Novák", "year": "asi 1935", "source": "album rodiny", "url": "https://example.org/a",
          "licence": "CC BY 4.0"}


def doc(seznam, img):
    return next(d for d in seznam if d["img"] == img)


pripad("údaje o snímku jsou u fotky v přehledu, u domu i u osoby; špatný odkaz vynechán s upozorněním",
       lambda rc, o, s, t: rc == 0
       and all({k: doc(x, "foto_udaje").get(k) for k in CEKANE} == CEKANE and "licenceUrl" not in doc(x, "foto_udaje")
               for x in (s["docs"], next(iter(s["houses"].values()))["docs"], next(iter(s["people"].values()))["docs"]))
       and "foto_udaje: licence_url:" in o and "javascript" in o,
       export(obrazky=["foto_udaje", "foto_hola"], dokumenty=UDAJE))
pripad("fotka bez údajů o snímku má v docs jen img a popisek jako dřív",
       lambda rc, o, s, t: rc == 0 and set(doc(s["docs"], "foto_hola")) == {"img", "caption", "people"}
       and set(doc(next(iter(s["houses"].values()))["docs"], "foto_hola")) == {"img", "caption"},
       export(obrazky=["foto_udaje", "foto_hola"], dokumenty=UDAJE))

# Rozměry výřezu (w, h) pro prohlížeč fotografií (components/Fotky.astro): u skutečného JPEG v přehledu, u domu
# i u osoby; u souboru, který JPEG není, se vynechají.
JPEG_400x300 = b"\xff\xd8\xff\xc0\x00\x11\x08\x01\x2c\x01\x90\x03" + b"\x01\x11\x00" * 3 + b"\xff\xd9"


def export_rozmery():
    v = export(obrazky=["foto_hola"], dokumenty=UDAJE)   # foto_hola má JPEG bez rozměrů (atrapa)
    zapis(os.path.join(v[3], "vyrezy", "foto_udaje.jpg"), JPEG_400x300, "wb")
    p = subprocess.run([*PY, "tools/export_web.py"], cwd=v[3], capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr, json.load(open(os.path.join(v[3], "web", "src", "data", "site.json"), encoding="utf-8")), v[3]


pripad("rozměry výřezu jdou k fotce v přehledu, u domu i u osoby; bez rozměrů se vynechají",
       lambda rc, o, s, t: rc == 0
       and all((doc(x, "foto_udaje").get("w"), doc(x, "foto_udaje").get("h")) == (400, 300)
               for x in (s["docs"], next(iter(s["houses"].values()))["docs"], next(iter(s["people"].values()))["docs"]))
       and "w" not in doc(s["docs"], "foto_hola"),
       export_rozmery())

# Galerie (components/Fotky.astro): skupina, poradi, par a format jdou k fotce v přehledu, u domu i u osoby jako
# group, order, pair, wide (platnost.galerie_snimku); text v poradi a jiný format se nepřenesou.
GALERIE = [{"img": "foto_tehdy", "popis": "Dům 1935", "domy": ["1"], "osoby": [1], "skupina": " tehdy ", "poradi": 2,
            "par": "foto_dnes", "format": "sirka"},
           {"img": "foto_dnes", "popis": "Dům 2026", "poradi": "1", "format": "vyska"}]

pripad("pole galerie jdou k fotce v přehledu, u domu i u osoby; neplatné poradi a format se vynechají",
       lambda rc, o, s, t: rc == 0
       and all({k: doc(x, "foto_tehdy").get(k) for k in ("group", "order", "pair", "wide")}
               == {"group": "tehdy", "order": 2, "pair": "foto_dnes", "wide": True}
               for x in (s["docs"], next(iter(s["houses"].values()))["docs"], next(iter(s["people"].values()))["docs"]))
       and not {"group", "order", "pair", "wide"} & set(doc(s["docs"], "foto_dnes")),
       export(obrazky=["foto_tehdy", "foto_dnes"], dokumenty=GALERIE))

# Vlastní položky menu (web.json → menu.navic): platné jdou do configu webu, adresa mimo web export zastaví.
LOGIN = {"nazev": "Test", "prihlaseni": {"odpoved": "ano"}}
NAVIC = [{"url": "/sousede/", "nazev": "Sousedé", "za": "/obec/"}]
pripad("menu.navic se stránkou webu jde do configu webu",
       lambda rc, o, s, t: rc == 0 and s["config"]["menu"]["navic"] == NAVIC,
       export(web={**LOGIN, "menu": {"navic": NAVIC}}))
pripad("menu.navic s javascript: export zastaví a řekne proč",
       lambda rc, o, s, t: rc != 0 and s is None and "menu.navic Zlá: adresa musí začínat /" in o,
       export(web={**LOGIN, "menu": {"navic": [{"url": "javascript:alert(1)", "nazev": "Zlá"}]}}))

print(f"\n{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
