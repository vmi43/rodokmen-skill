"""Test rozpočtu obrázků v tools/slusne.py (ROZPOCET): obrázkový server, který počítá požadavky za delší okno
(SOA Litoměřice, HTTP 429 při rychlém stahování 27.–28. 11. 2026), pustí nejvýš N obrázků za S sekund a pak nástroj
sám počká. Dotazy rozpočet nebrzdí. Převzato z upstreamu vzoha/dejiny-domu-skill (eb7e19c), přepsáno na naši brzdu.

Z kořene repozitáře, složka s testovaným slusne.py je argument:
  python3 -I tests/brzda/test_rozpocet.py shared/tools
  (Windows: python -I -X utf8 …)
Nic nestahuje (pockej() jen rezervuje termín), stav brzdy je v dočasné složce (SLUSNE_STAV). Běží asi 2 s.
"""
import os, sys, tempfile, time

TOOLS = os.path.abspath(sys.argv[1])
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="slusne_rozpocet_")
sys.path.insert(0, TOOLS)
import slusne  # noqa: E402

VYSLEDKY = []
LITOMERICE = "https://images.soalitomerice.cz/ximage/matriky/zoomify/cz/archives/CZ-214000010/NAD-856/dao/images/0701/x.jpg"


def check(popis, ok, detail=""):
    VYSLEDKY.append(ok)
    print(f"{'OK ' if ok else 'CHYBA'} {popis}{'' if ok else ' – ' + detail}")


# 1) Nastavení pro SOA Litoměřice
rozpocet = getattr(slusne, "ROZPOCET", {})
check("SOA Litoměřice má rozpočet 150 obrázků za 10 min", rozpocet.get("images.soalitomerice.cz") == (150, 600),
      f"ROZPOCET = {rozpocet!r}")
check("SOA Litoměřice má rozestup obrázků 0,5 s", slusne._skupina("images.soalitomerice.cz")[1] == (2.0, 0.5),
      f"{slusne._skupina('images.soalitomerice.cz')!r}")
check("dlaždice soal_zoomify.py se počítá jako obrázek", slusne.je_obrazek(LITOMERICE), LITOMERICE)

# 2) Malý rozpočet na smyšleném webu: 3 obrázky za 0,6 s, rozestupy bez vlivu
H = "obrazky.rozpocet.test"
slusne.LIMITY[H] = (0.0, 0.0)
rozpocet[H] = (3, 0.6)
t = time.time()
for _ in range(3):
    slusne.pockej(H, obrazek=True)
check("první 3 obrázky bez čekání", time.time() - t < 0.3, f"{time.time() - t:.2f} s")
slusne.pockej(H, obrazek=True)
check("4. obrázek počká na konec okna prvního", time.time() - t >= 0.55, f"{time.time() - t:.2f} s")

t = time.time()
slusne.pockej(H, obrazek=False)
check("dotazy rozpočet nebrzdí", time.time() - t < 0.3, f"{time.time() - t:.2f} s")

# 3) Rozpočet je společný procesům: termíny jsou ve stavu webu na disku
st = slusne._nacti(slusne._cesta(H))
check("termíny rozpočtu jsou ve stavu webu", len(st.get("rozpocet", [])) == 3, f"{st.get('rozpocet')!r}")

# 4) Po vypršení okna se staré termíny zahodí, stav neroste
time.sleep(0.7)
t = time.time()
slusne.pockej(H, obrazek=True)
st = slusne._nacti(slusne._cesta(H))
check("po vypršení okna obrázek bez čekání", time.time() - t < 0.3, f"{time.time() - t:.2f} s")
check("stav drží jen termíny v okně", len(st.get("rozpocet", [])) == 1, f"{st.get('rozpocet')!r}")

# 5) Web bez rozpočtu nemá v stavu nic navíc
J = "jiny.rozpocet.test"
slusne.LIMITY[J] = (0.0, 0.0)
for _ in range(5):
    slusne.pockej(J, obrazek=True)
check("web bez rozpočtu termíny nezapisuje", "rozpocet" not in slusne._nacti(slusne._cesta(J)))

print(f"\n{sum(VYSLEDKY)}/{len(VYSLEDKY)} v pořádku")
sys.exit(0 if all(VYSLEDKY) else 1)
