# Testy brzdy proti zablokování archivem

Regresní testy pro `shared/tools/slusne.py` (brzda) a `shared/tools/hlidac_site.py` (volitelný hlídač).
Ve složce skillu nejsou, aby se nekopírovaly uživatelům. Nic nestahují z internetu: brzdu zkoušejí na lokálních serverech
(127.0.0.2 a 127.0.0.3 – localhost brzda záměrně nebrzdí), hlídači jen posílají JSON jako Claude Code.

Z kořene repozitáře, přes obal (testy samy obsahují příkazy s curl):

    python3 -I shared/tools/slusne.py tests/brzda/test_brzda.py shared/tools/slusne.py
    python3 -I shared/tools/slusne.py tests/brzda/test_hlidac.py shared
    python3 -I shared/tools/slusne.py tests/brzda/test_mezipamet.py shared/tools   # mezipaměť: jen celé obrázky
    python3 -I tests/brzda/test_rozpocet.py shared/tools   # rozpočet obrázků (SOA Litoměřice), bez sítě
    python3 -I tests/brzda/test_certifikat.py shared/tools   # rada s truststore při neověřeném certifikátu (openssl)
    python3 -I tests/brzda/test_prohlizec.py shared/tools   # cache.py uloz/najdi: snímky z prohlížeče (eBadatelna, FamilySearch)
    python3 -I tests/brzda/test_z_chromu.py shared/tools   # cache.py z-chromu: snímek ZA Opava / AHMP z mezipaměti Chromu (bez sítě)

Na Windows `python -I -X utf8` a obojí pustit z Git Bashe i z PowerShellu. `ROZSIRENI=0` spustí u brzdy jen základní testy
(bez heredocu, prodlužování stopky, podprocesů a opakovaného souběhu vláken).

Výsledky na Windows 11 (Python 3.13, Git Bash, PowerShell 7), 2. 11. 2026:

| | Git Bash | PowerShell |
|---|---|---|
| `test_brzda.py`, 0.6.0 (základní testy) | 16 z 19 | 16 z 19 (bash s curl nebrzdí) |
| `test_brzda.py`, tato větev | 24 z 24 | 24 z 24 |
| `test_hlidac.py`, 0.6.0 | 39 z 59 | 0 z 59 (příkaz hooku se nespustí) |

Na macOS je pro 127.0.0.2 potřeba alias na lo0 (`sudo ifconfig lo0 alias 127.0.0.2 up`, stejně pro .3, .4 a .5);
bez něj jde `test_brzda.py` pustit v Dockeru (`python:3.12-bookworm`). Aliasy zmizí po restartu a v sandboxu Claude Code
test neběží (bind selže), pouští se mimo sandbox. Zkušenost uživatele z macOS (2. 11. 2026): `test_brzda.py` 24 z 24
i `test_mezipamet.py` prošly jen s aliasy `.2` a `.3`; zavřený port z testu 9 (`.4`) alias nepotřebuje. U testu na
tiché spojení (`.5`, případ 9b) alias potřeba je: bez něj test spadne na `bind` s `Can't assign requested address`
(ověřeno 10. 12. 2026 na 0.10.3; s aliasy `.2`, `.3` a `.5` prošel `test_brzda.py` 25 z 25 a `test_mezipamet.py` 15 z 15).

Od 0.6.1 zapisuje `novy_projekt.py --hlidac` na Windows hook bez shellu (`command` + `args`), takže nezáleží na tom,
jestli hooky běží v Git Bashi, nebo v PowerShellu. `test_hlidac.py` zkouší tvar bez shellu vždy, shellový tvar jen mimo
Windows. Výsledky 0.6.1, 2. 11. 2026: macOS a Linux (Docker) `test_brzda.py` 24 z 24 (Linux), `test_hlidac.py` 69 z 69
přes bash i bez shellu. Na Windows zatím neověřeno.
