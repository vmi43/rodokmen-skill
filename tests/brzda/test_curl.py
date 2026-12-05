#!/usr/bin/env python3
"""Brzda u `slusne.py curl …`: adresa bez https://, víc adres, rozsahy [..]/{..}, vlastní -w a -L (přesměrování).

Nic nestahuje: místo curlu běží podvržený skript (SLUSNE_CURL), který jen zapíše argumenty a podle -w vypíše
stavový kód z FAKE_KOD; FAKE_PRESMER (JSON {adresa: [kód, cíl]}) nasimuluje přesměrování. Stav brzdy je v dočasné složce (SLUSNE_STAV).

    python3 -I tests/brzda/test_curl.py shared/tools/slusne.py
"""
import json, os, subprocess, sys, tempfile

SLUSNE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "shared/tools/slusne.py")
TMP = tempfile.mkdtemp(prefix="test_curl_")
FAKE = os.path.join(TMP, "fakecurl.py")
LOG = os.path.join(TMP, "log")
with open(FAKE, "w", encoding="utf-8") as f:
    f.write(r'''import sys, os, json
a = sys.argv[1:]
if a == ["--version"]:
    print("curl 8.5.0 (fake)"); sys.exit(0)
open(os.environ["FAKE_LOG"], "a", encoding="utf-8").write(json.dumps(a) + "\n")
w = None
for i, x in enumerate(a):
    if x in ("-w", "--write-out"): w = a[i + 1]
url = next((x[6:] if x.startswith("--url=") else x for x in a if "://" in x), "")
kod, cil = json.loads(os.environ.get("FAKE_PRESMER", "{}")).get(url, [os.environ.get("FAKE_KOD", "200"), ""])
if w:
    w = w.replace("%{http_code}", str(kod)).replace("%{url_effective}", url).replace("%{redirect_url}", cil)
    w = w.replace("\\n", "\n")   # jako skutečný curl: \n v -w (zpětné lomítko + n) = nový řádek
    for i, part in enumerate(w.split("%{stderr}")):
        (sys.stdout if i == 0 else sys.stderr).write(part)
''')
if os.name == "nt":
    CURL = os.path.join(TMP, "fakecurl.cmd")
    # cmd.exe čte .cmd v kódování konzole (OEM, např. cp852) – v UTF-8 by cesta s „Tomáš“ nešla najít
    open(CURL, "w", encoding="oem").write(f'@"{sys.executable}" "{FAKE}" %*\n')
else:
    CURL = os.path.join(TMP, "fakecurl")
    open(CURL, "w").write(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n')
    os.chmod(CURL, 0o755)

vysledky = []


def curl(*args, kod="200", stav="a", presmer=None):
    open(LOG, "w").close()
    env = dict(os.environ, SLUSNE_CURL=CURL, SLUSNE_STAV=os.path.join(TMP, "stav_" + stav), FAKE_LOG=LOG, FAKE_KOD=kod,
               FAKE_PRESMER=json.dumps(presmer or {}))
    p = subprocess.run([sys.executable, "-I", SLUSNE, "curl", *args], capture_output=True, text=True, encoding="utf-8",
                       env=env)
    volani = [json.loads(r) for r in open(LOG, encoding="utf-8").read().splitlines()]
    return p.returncode, p.stdout, p.stderr, volani


def over(nazev, podminka, info=""):
    vysledky.append(podminka)
    print(f"[{'OK ' if podminka else 'CHYBA'}] {nazev} {info}")


k, out, err, v = curl("-s", "www.mza.cz/actapublica/matrika/detail/1")
over("adresa bez https:// na zakázaný web se zastaví", k == 3 and not v and "MZA" in err, f"kód {k}")

k, out, err, v = curl("-s", "-O", "https://img.example.cz/a.jpg", "-O", "https://img.example.cz/b.jpg")
over("dvě adresy v jednom curl odmítne", k == 2 and not v, f"kód {k}")

k, out, err, v = curl("-s", "-O", "https://img.example.cz/img[1-200].jpg")
over("rozsah [1-200] odmítne", k == 2 and not v, f"kód {k}")

k, out, err, v = curl("-s", "-O", "https://img.example.cz/{a,b}.jpg")
over("rozsah {a,b} odmítne", k == 2 and not v, f"kód {k}")

k, out, err, v = curl("-sg", "-o", "x.jpg", "https://img.example.cz/a[1].jpg")
over("s -g závorku pustí", k == 0 and len(v) == 1, f"kód {k}")

k, out, err, v = curl("-s", "-o", "out.jpg", "https://img.example.cz/x.jpg")
over("hodnota -o („out.jpg“) není druhá adresa", k == 0 and len(v) == 1, f"kód {k}")

k, out, err, v = curl("-sSLo", "pracovni/x.jpg", "https://img.example.cz/x.jpg")
over("sloučené -sSLo bere další argument jako soubor", k == 0 and len(v) == 1, f"kód {k}")

k, out, err, v = curl("-s", "-o", "x.jpg", "-w", "%{http_code}", "https://digi.nacr.cz/prihlasky2/x", kod="429", stav="b")
over("vlastní -w: výstup uživateli zůstane", out == "429", repr(out))
over("vlastní -w: 429 web zastaví", k == 3 and "zastaven" in err, f"kód {k}")
k2, _, err2, v2 = curl("-s", "https://digi.nacr.cz/prihlasky2/y", stav="b")
over("po 429 další dotaz neodejde", k2 == 3 and not v2, f"kód {k2}")

# -L: přesměrování sleduje brzda sama, cíl prochází zákazem (dřív curl -L stáhl i zakázaný digi.ahmp.cz)
A, B = "https://katalog.ahmp.cz/pragapublica/", "https://digi.ahmp.cz/pragapublica/human/challenge"
k, out, err, v = curl("-sL", "-o", "x.html", A, presmer={A: [302, B]}, stav="c")
over("-L na zakázaný web se zastaví před stažením cíle", k == 3 and len(v) == 1 and "AHMP" in err, f"kód {k}, volání {len(v)}")
over("-L se curlu nepředá", v and not any(x in ("-L", "-sL", "--location") for x in v[0]), str(v[:1]))

C, D = "https://img.example.cz/a", "https://img2.example.cz/b.jpg"
k, out, err, v = curl("-sSLo", "y.jpg", C, presmer={C: [301, D]}, stav="d")
over("-L na povolený web: druhý dotaz na cíl", k == 0 and len(v) == 2 and D in v[1] and C not in v[1], f"kód {k}, volání {len(v)}")
over("sloučené -sSLo: zbude -sSo s hodnotou", v and "-sSo" in v[0] and v[0][v[0].index("-sSo") + 1] == "y.jpg", str(v[:1]))

k, out, err, v = curl("-s", "-o", "y.jpg", C, presmer={C: [301, D]}, stav="e")
over("bez -L se přesměrování nesleduje", k == 0 and len(v) == 1, f"volání {len(v)}")

k, out, err, v = curl("-sL", "-o", "y.jpg", "-w", "%{http_code}", C, presmer={C: [302, D]}, stav="f")
over("-L s vlastním -w: vypíše se jen poslední skok", out == "200", repr(out))

k, out, err, v = curl("-sL", "-d", "q=1", "--data-urlencode", "x=2", C, presmer={C: [302, D]}, stav="g")
over("-L po 302: další dotaz bez dat (GET jako curl)", len(v) == 2 and "q=1" in v[0] and "q=1" not in v[1]
     and "--data-urlencode" not in v[1], str(v[1:]))

k, out, err, v = curl("-sL", "-d", "q=1", C, presmer={C: [307, D]}, stav="h")
over("-L po 307: data zůstanou", len(v) == 2 and "q=1" in v[1], str(v[1:]))

E = "https://img.example.cz/smycka"
k, out, err, v = curl("-sL", "--max-redirs", "2", E, presmer={E: [302, E]}, stav="i")
over("smyčka přesměrování skončí po --max-redirs", k == 47 and len(v) == 3, f"kód {k}, volání {len(v)}")

k, out, err, v = curl("-s", "--location", "--url", C, presmer={C: [302, B]}, stav="j")
over("--location s --url: zakázaný cíl se zastaví", k == 3 and len(v) == 1, f"kód {k}, volání {len(v)}")

print(f"\n{sum(vysledky)} z {len(vysledky)} testů prošlo")
sys.exit(0 if all(vysledky) else 1)
