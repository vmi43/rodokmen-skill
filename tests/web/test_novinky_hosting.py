"""Test stránky „Co je nového“ (data/novinky.md) a hesla na vlastním hostingu (web.json → prihlaseni.hosting)
v tools/export_web.py, platnost.py, kontrola.py a zapis.py.

Z kořene repozitáře, složka `shared` je argument:
  python3 -I tests/web/test_novinky_hosting.py shared
  (Windows: python -I -X utf8 …)
Každý případ si postaví vlastní dočasný projekt s vymyšlenými daty. Nic nestahuje a nespouští npm.
Případy novinek a hostingu podle tests/test_nastroje.py z vzoha/dejiny-domu-skill (eb7e19c); oddělené `--hosting` je naše.
"""
import datetime, json, os, shutil, subprocess, sys, tempfile

SHARED = os.path.abspath(sys.argv[1])
PY = [sys.executable, "-I", "-X", "utf8"]
VYSLEDKY = []
DNES = datetime.date.today()


def zapis(cesta, text):
    os.makedirs(os.path.dirname(cesta), exist_ok=True)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def cti(*cesta):
    with open(os.path.join(*cesta), encoding="utf-8") as f:
        return f.read()


def projekt(web, novinky=None, zaznamy=(), fotka=False):
    tmp = tempfile.mkdtemp(prefix="novinky_")
    zapis(os.path.join(tmp, "data", "STAV.md"), "x")
    zapis(os.path.join(tmp, "data", "osoby.py"), "P = {1: dict(n='Jan Novák', st='fam')}\nSIDE = []\nLINES = {}\nSAME = {}\n")
    zapis(os.path.join(tmp, "data", "web.json"), json.dumps({"nazev": "Test", **web}))
    zapis(os.path.join(tmp, "data", "zaznamy.json"), json.dumps(list(zaznamy)))
    if fotka:
        zapis(os.path.join(tmp, "data", "dokumenty.json"), json.dumps([{"img": "f", "popis": "x", "verejne": False}]))
        zapis(os.path.join(tmp, "vyrezy", "f.jpg"), "x")
    if novinky is not None:
        zapis(os.path.join(tmp, "data", "novinky.md"), novinky)
    for rel in ("prihlaseni.sablona.html", "nginx.sablona.conf", os.path.join("netlify", "brana.sablona.js")):
        os.makedirs(os.path.dirname(os.path.join(tmp, "web", rel)), exist_ok=True)
        shutil.copy(os.path.join(SHARED, "template", "web", rel), os.path.join(tmp, "web", rel))
    shutil.copytree(os.path.join(SHARED, "tools"), os.path.join(tmp, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
    return tmp


def spust(tmp, nastroj, *argy, vstup=None):
    p = subprocess.run([*PY, os.path.join("tools", nastroj), *argy], cwd=tmp, capture_output=True, text=True,
                       encoding="utf-8", input=vstup)
    return p.returncode, p.stdout + p.stderr


def pripad(nazev, funkce, **kw):
    tmp = projekt(**kw)
    try:
        ok, vystup = funkce(tmp)
    except Exception as e:   # noqa: BLE001 – chybějící soubor nebo klíč = selhání případu, ne pád testu
        ok, vystup = False, f"{type(e).__name__}: {e}"
    shutil.rmtree(tmp, ignore_errors=True)
    VYSLEDKY.append(bool(ok))
    print(("OK  " if ok else "SELHÁNÍ ") + nazev + ("" if ok else f"\n{vystup}"))


def config(tmp):
    return json.loads(cti(tmp, "web", "src", "data", "site.json"))["config"]


def gen(tmp, jmeno):
    return cti(tmp, "web", "src", "generated", jmeno)


def oddily(*dny):
    """Oddíly staré zadaný počet dní (záporné = budoucnost)."""
    casti = []
    for d in dny:
        x = DNES - datetime.timedelta(days=d)
        casti.append(f"## {x.day}. {x.month}. {x.year}\n- Před {d} dny.\n")
    return "# Co je nového\n<!-- poznámka pro Clauda -->\n" + "\n".join(casti)


BRANA = {"prihlaseni": {"odpoved": "lipa"}}


def stav(ma, na_uvodu, v_archivu=(), v_uvodu=(), ne_v_uvodu=(), hlaska=""):
    def over(tmp):
        rc, o = spust(tmp, "export_web.py")
        c, vse, nove = config(tmp), gen(tmp, "novinky.md"), gen(tmp, "novinky_nove.md")
        ok = (rc == 0 and c["maNovinky"] is ma and c["noveNovinky"] == na_uvodu and all(x in vse for x in v_archivu)
              and all(x in nove for x in v_uvodu) and not any(x in nove for x in ne_v_uvodu) and hlaska in o
              and "poznámka pro Clauda" not in vse and "# Co je nového" not in vse)
        return ok, f"{o}\n{c}\n{vse}\n---\n{nove}"
    return over


pripad("bez souboru: nic, ale oba soubory pro šablonu vzniknou", stav(False, 0), web=BRANA)
pripad("na úvod nejvýš tři oddíly s nadpisem ###, archiv má všechny",
       stav(True, 3, ("Před 200 dny", "Před 30 dny"), ("### ", "Před 20 dny"), ("Před 30 dny",)),
       web=BRANA, novinky=oddily(0, 10, 20, 30, 200))
pripad("hranice 92 dní: 92 ano, 93 ne", stav(True, 1, (), ("Před 92 dny",), ("Před 93 dny",)), web=BRANA, novinky=oddily(92, 93))
pripad("budoucí datum na úvod nejde a hlásí se", stav(True, 1, ("Před -5 dny",), ("Před 1 dny",), ("Před -5",), "je v budoucnu"),
       web=BRANA, novinky=oddily(-5, 1))
pripad("nadpis, který není datum, zůstane v archivu a hlásí se", stav(True, 0, ("Bez data",), hlaska="„Jaro 2026“ není datum"),
       web=BRANA, novinky="## Jaro 2026\n- Bez data.\n")
pripad("neexistující datum (31. 2.) nespadne", stav(True, 0, hlaska="„31. 2. 2026“ není datum"), web=BRANA, novinky="## 31. 2. 2026\n- x\n")
pripad("\"novinky\": false stránku vypne i se souborem", stav(False, 0), web={**BRANA, "novinky": False}, novinky=oddily(0))
pripad("jen nadpis souboru = žádné novinky", stav(False, 0), web=BRANA, novinky="# Co je nového\n")


def vypnout(tmp):
    rc, o = spust(tmp, "zapis.py", "web", "novinky", "-", vstup="false\n")
    return rc == 0 and json.loads(cti(tmp, "data", "web.json"))["novinky"] is False, o


pripad("příkaz z web.md zapíše \"novinky\": false", vypnout, web=BRANA)


def obsahuje(nastroj, text, rc_ok=True, *argy, ne=False):
    def over(tmp):
        rc, o = spust(tmp, nastroj, *argy)
        return (rc == 0) is rc_ok and (text in o) is not ne, f"rc={rc}\n{o}"
    return over


pripad("nefunkční odkaz v novinkách export ohlásí", obsahuje("export_web.py", "nefunkční odkaz /osoba/nikdo/ v novinky.md"),
       web=BRANA, novinky=oddily(0) + "- [x](/osoba/nikdo/)\n")
pripad("kontrola hlásí pracovní poznámku v novinkách", obsahuje("kontrola.py", "novinky.md: pracovní poznámka"),
       web=BRANA, novinky=oddily(0) + "- viz data/osoby.py\n")
pripad("kontrola: citlivá nedávná věc v novinkách je CITLIVÉ", obsahuje("kontrola.py", "CITLIVÉ (novinky.md)"),
       web=BRANA, novinky=oddily(0) + "- Rozvod v roce 1990.\n")
pripad("kontrola: stará věc pod dnešním datem nasazení CITLIVÉ není", obsahuje("kontrola.py", "CITLIVÉ", ne=True),
       web=BRANA, novinky=oddily(0) + "- Nemanželské dítě z roku 1780.\n")
pripad("zápis citovaný v novinkách nejde smazat", obsahuje("zapis.py", "data/novinky.md", False, "--smazat", "z1"),
       web=BRANA, novinky=oddily(0) + "- [křest](/zdroj/z1/)\n", zaznamy=[{"klic": "z1", "druh": "N"}])

# Heslo na hostingu
HOSTING = {"prihlaseni": {"hosting": True}}
pripad("hosting: export hlásí heslo na hostingu, ne otevřený web", obsahuje("export_web.py", "heslem na hostingu"), web=HOSTING)


def fotka(videt):
    def over(tmp):
        rc, o = spust(tmp, "export_web.py")
        return rc == 0 and os.path.exists(os.path.join(tmp, "web", "public", "img", "f.jpg")) is videt, o
    return over


pripad("hosting: fotka s verejne: false na webu je", fotka(True), web=HOSTING, fotka=True)
pripad("bez hostingu a odpovědi na webu není", fotka(False), web={}, fotka=True)
for nazev, login, argy, projde in (
        ("hosting + --nasazeni --hosting projde", {"hosting": True}, ("--nasazeni", "--hosting"), True),
        ("otevřený web + --nasazeni --hosting projde", {"otevreny": True}, ("--nasazeni", "--hosting"), True),
        ("jen odpověď + --nasazeni --hosting skončí chybou (otázka na hostingu neběží)", {"odpoved": "lipa"}, ("--nasazeni", "--hosting"), False),
        ("nic + --nasazeni --hosting skončí chybou", {}, ("--nasazeni", "--hosting"), False),
        ("hosting + samotné --nasazeni (Netlify…) skončí chybou", {"hosting": True}, ("--nasazeni",), False),
        ("hosting i odpověď + samotné --nasazeni projde (chrání otázka)", {"hosting": True, "odpoved": "lipa"}, ("--nasazeni",), True)):
    pripad(nazev, obsahuje("export_web.py", "", projde, *argy), web={"prihlaseni": login})
for login, text in (({"hosting": True, "otevreny": True}, "otevreny i hosting"), ({"hosting": "false"}, "má být true nebo false")):
    pripad(f"{json.dumps(login)}: kontrola hlásí chybu", obsahuje("kontrola.py", text, False), web={"prihlaseni": login})
    pripad(f"{json.dumps(login)}: export skončí chybou", obsahuje("export_web.py", text, False), web={"prihlaseni": login})

print(f"{sum(VYSLEDKY)} z {len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
