# Stav rodokmenu a pravidla práce

Tento soubor je vstupní bod. Po každém restartu (nová konverzace, zkrácený kontext) ho Claude čte jako první,
pak konec `research_log.md` a sekci „Rozpracováno“.

## Pro koho
- Výchozí osoba: (doplnit – jméno, rok a místo narození)
- Kdo s Claudem pracuje a jak chce komunikovat: (doplnit)

## Kde co je
| Soubor | Obsah |
|---|---|
| `data/osoby.py` | Přímí předci podle Kekulého čísla + rody, boční příbuzní, otevřené otázky, hypotézy. |
| `data/zaznamy.json` | Každý použitý zápis z matriky (klíč = název obrázku). |
| `data/svazky.json` | Matriční svazky (archiv, signatura, odkaz). |
| `data/prepisy.json` | Přepis originálu a český překlad každého zápisu. |
| `data/zvyrazneni.json` | Rámečky – které místo výřezu čteme. |
| `data/research_log.md` | Deník VŠECH hledání, i neúspěšných. |
| `data/stopy.md` | Stopy bez vazby na přímého předka (kmotři, svědci, jmenovci). Otevřít, až se linie zasekne. |
| `data/STAV_archiv.md` | Starší stavy z tohoto souboru, doslova (vznikne při prvním přesunu). Na začátku konverzace nečíst, jen prohledávat. |
| `data/udaje_od_rodiny.md` | Co řekla rodina, rodinné dokumenty. |
| `data/zajimavosti.md`, `data/pribeh.md` | Texty na web. |
| `data/archivni_dotazy.md` | Co by šlo zjistit jen v archivu. |
| `data/plan_pramenu.md` | Jen u dějin domu: které prameny k domu projít, jejich stav a kolik se přečetlo. |
| `data/ke_stazeni.md` | Jediný seznam knih, které musí stáhnout uživatel ručně (kniha, roky, snímky, proč, odkaz, stav). |
| `data/stazene_svazky.md` | Přehled stažených knih (vyrábí `tools/prehled_svazku.py`, ručně neupravovat). |
| `data/mista.json`, `data/dokumenty.json`, `data/web.json` | Mapa, rodinné fotky a dokumenty, nastavení webu. |
| `vyrezy/`, `zdroje/` | Výřezy zápisů pro web (1800 px) a v plném rozlišení. |
| `dokumenty/` | Rodinné dokumenty a fotky od uživatele (originály). |
| `pracovni/` | Pracovní soubory (stažené stránky, kontrolní obrázky) – nejdou na web. |
| `web/` | Rodinný web. `cd web && npm run nahled` (data + sestavení + náhled); po změně dat stačí `npm run data && npm run build`. |

## Pravidla
1. Než něco ohlásím jako nové, prohledám `osoby.py`, `zaznamy.json` a `research_log.md` (jméno, místo, rok).
2. Údaj je „doloženo“ (doc) jen tehdy, když jsem ho přečetl přímo na snímku. Čtení od pomocníků ověřím sám.
3. Každé hledání (i neúspěšné) zapíšu do `research_log.md`.
4. Nejistá čtení označím (?) – nic nedomýšlím.
5. Ke každému novému zápisu: výřez (`tools/vyrez.py`), rámeček (`tools/ramecek.py`) a přepis s překladem.
6. Po změně dat spustím `python3 -I tools/kontrola.py`.
7. Tento soubor drží jen poslední stav. Při zápisu nového přesunu předchozí doslova na začátek `data/STAV_archiv.md`; co má platit dál, patří sem do Pravidel, úkoly do `todo.md`, nálezy do deníku.

## Rozpracováno (jen poslední stav)
- (zatím nic)
