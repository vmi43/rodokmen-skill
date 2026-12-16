# Co je nového

Změny ve skillu rodokmen, nejnovější verze nahoře. Každá verze má na GitHubu i
[vydání (Releases)](https://github.com/vmi43/rodokmen-skill/releases) – kdo chce dostávat upozornění,
dá v repozitáři **Watch → Custom → Releases**.

Projekt založený starší verzí Claude sám nabídne aktualizovat (pozná to podle souboru `VERZE`).

## 0.10.5 – 17. 12. 2026

**Po aktualizaci projektu**
- Spusť ve složce `web/` `npm run data` a `npm run build`; vyrobí se tím vějíře rodičů a prarodičů.

**Novinky**
- Na stránce s vějířem jde vybrat, kdo je uprostřed: výchozí osoba, rodiče nebo prarodiče. Jejich vějíře se vyrobí při `npm run data` a načtou se až po výběru.
- Vějíř předků jako plakát i pro jiného předka než výchozí osobu: `fan_chart.py vystupy/ --stred 4` dá doprostřed třeba dědečka (číslo 4) a uloží `rodokmen_vejir_4.*` vedle hlavního plakátu.
- Gruntovní (pozemkové) knihy a urbáře SOA Plzeň a okresních archivů kraje (Klatovy, Domažlice, Tachov…) na Porta fontium stahuje Claude nástrojem `portafontium.py` v plném rozlišení stejně jako matriky. Stačí adresa knihy z prohlížeče. (Převzato z `sarsonj/rodokmen-skill` 0.12.3.)
- Přehled stažených knih po archivech a farnostech v `data/stazene_svazky.md` (`prehled_svazku.py`); obnoví se po každém zařazení.
- `zarad.py` pozná knihu staženou podruhé, složí název matriky z polí stránky archivu, upozorní na překlep v názvu, opíše rozvržení knihy do `obsah.md` a řádek v `ke_stazeni.md` najde i podle názvu.
- `indexy.py mapa` umí víc rozsahů na písmeno (`K=23-32,72`) a oddíly rejstříku (`H/N=93-94`); nejisté datum `pridej` zkrátí místo odmítnutí celé dávky.
- `kontrola.py` upozorní na přerostlý `STAV.md`.

**Opravy**
- `indexy.py pridej` už nezahodí druhého stejnojmenného člověka na téže straně rejstříku.
- `zarad.py` u české verze stránky eBadatelny nezapisoval obce knihy.
- `zapis.py web` odmítne hodnotu omylem obalenou do objektu a při změně seznamu zachová odsazení souboru.
- `mista.py` u víceslovné obce najde i skloňované tvary („z Dlouhé Lhoty“).
- `kontrola.py` nehlásí jako chybějící nástroj pomocný skript, který leží v `pracovni/`.

**Návody**
- Když se zápis nedaří přečíst, Claude nejdřív zjistí příčinu (rozlišení, kontrast, písmo, chybějící kontext) a zkusí ji odstranit. Když to nejde, napíše, co přečetl, proč zbytek ne a co pomůže. (Převzato z `sarsonj/rodokmen-skill` 0.12.2.)
- Husté písmo gruntovních knih 18. století čte z úzkých pruhů po 3–4 řádcích v šedé se zvýšeným kontrastem.
- Index knihy: jak párovat posunuté sloupce rejstříku (podle pořadí, jen když sedí počty), kam rejstřík odkazuje (značka knihy = „Původní název“), písmeno pokračující na konci rejstříku, co dělat, když rejstřík zápis vynechá, levnější čtení po půlkách dvoustrany a opravené odhady ceny.
- Civilní matriky okresních úřadů („OÚ“) v eBadatelně: co v nich je a co ne.
- `STAV.md` drží jen poslední stav, starší jdou do `data/STAV_archiv.md` (návod na úklid v `data.md`). Stopy bez vazby na přímého předka mají vlastní `data/stopy.md`, fronta v `todo.md` tak neroste. Při čistém přepisu rejstříků Claude skill nenačítá, šetří to kontext (šablona `CLAUDE.md`, jen nové projekty).

## 0.10.4 – 16. 12. 2026

Vydání přebírá opravy a nové funkce z projektu `vzoha/dejiny-domu-skill` (do verze 0.18.0) s našimi úpravami. Většina nových nástrojů slouží domu i rodokmenu. Číslo 0.10.4 navazuje na naši řadu, s verzemi upstreamu `sarsonj/rodokmen-skill` nesouvisí.

**Po aktualizaci projektu**
- Spusť ve složce `web/` `npm install`, pak `npm run data` a `npm run build`.
- Odkazy na prameny na konci vět se na webu nově ukážou jako čísla poznámek pod čarou, i v už hotových textech. Soubory v `data/` se nemění.
- Vlastní `STRED` v `places.js` a vlastní položky menu v `Base.astro` zůstanou zachované, ale aktualizace je vypíše *Ke kontrole*. Nově je nahradí `pojmy.stred` a `menu.navic` ve `web.json`, které další aktualizace nepřepíše.

**Novinky – hledání a prameny**
- `ortofota.py`: řada leteckých snímků domu 1998–2023 se stejným výřezem, k tomu ročníky čtyř krajů (jen ke čtení).
- `ocr.py` a `ocr_hledej.py`: přepis vlastních skenů tisku (kronika, Heimatbuch) Tesseractem a hledání jmen i ve zkomoleném textu. Tesseract je nepovinný.
- `dnnt.py`: tisk 20. století v Krameriu NK – úryvky z neveřejných stran, veřejné kopie v jiných knihovnách a čtecí list pro vás. Neveřejné strany nestahuje.
- `kniha.py`: které české knihovny knihu mají a jestli má DNB její naskenovaný obsah.
- `obeti.py`: Databáze obětí (holocaust.cz) podle adresy nebo jména. Podmínky databáze potvrzuje uživatel sám v terminálu.
- `aron_search.py scitani "Obec"` najde v ARONu sčítací operáty 1857–1921 i s počtem snímků.
- `kramerius.py`: pět krajských knihoven mimo Českou digitální knihovnu, `knihy` (knihy s obcí v názvu), `--tituly` a `stranky`.
- `cuzk_archiv.py`: výkaz ploch, topografické mapy S-1952, Základní mapy 1 : 10 000, přímý odkaz na list a pracovní náhledy leteckých snímků (`lms --nahled`).
- `elipsa.py` spočítá elipsu z rohů budov (`--uvnitr`, `--venku`) nebo z parcely (`--parcela`); elipsa je nově tmavě modrá.
- `sdileni.py` čte z Mapy matrik i SOA Zámrsk, Třeboň a Litoměřice, ZA Opava, MZA a AHMP.

**Novinky – web a příběhy**
- Fotky na celou obrazovku, skupiny fotek a dvojice tehdy – dnes; pod fotkou autor, rok, zdroj a licence.
- Stránka „Co je nového“ z `data/novinky.md`, nejnovější oddíly i na úvodní stránce.
- Poznámky pod čarou v příbězích a zajímavostech, prameny sbalené na konci stránky.
- `web.json`: vlastní položky menu (`menu.navic`), jiné popisky (`menu.popisky`) a osada nebo čtvrť místo obce (`pojmy`).
- Staré mapy mají odkaz na plné rozlišení a na originál; odkazy fungují i ve zdrojích časové osy.
- `pribeh_stranka.py` udělá z příběhu jednu stránku pro rodinu (mail, mobil, tisk), bez webu. Výstup je ve `vystup/`, mimo git.
- Fotka s `"verejne": false` se ukáže jen na webu za přihlášením.
- Web na běžném webhostingu chráněný heslem hostingu: `prihlaseni.hosting` a `--nasazeni --hosting`.
- `npm run uklid` uvolní místo ve složce webu.

**Novinky – kontrola**
- `kontrola.py` upozorní na zápis bez čísla snímku, dva svazky se stejným odkazem, pracovní poznámky v textech webu a údaje o obyvatelích domu narozených v posledních 100 letech.

**Opravy**
- Na otevřený web se mohl dostat snímek, který archiv nedovoluje zveřejnit, když se název souboru lišil velikostí písmen (`Z1.jpg` a zápis `z1`). Máte-li otevřený web, po aktualizaci ho znovu sestavte a nasaďte.
- `kramerius.py` při hledání podle roku nevyřadí noviny a časopisy, čte text správně a přístup k dílu určuje podle licence.
- `mista.py ruian` najde dům s evidenčním číslem i dům s číslem popisným a orientačním („Dlouhá 12/3“).
- `soal_zoomify.py` při velkém zmenšení nestahuje špatné dlaždice. U snímků SOA Litoměřice nástroje hlídají nejvýš 150 dlaždic za 10 minut, aby archiv přístup nezablokoval.
- Export a kontrola nespadnou na adrese bez názvu serveru a odmítnou odkaz, který skrytě vede na cizí web.
- Ikona hledání v menu webu je u položky Hledat i u projektů s domy.
- Služby ČÚZK (RÚIAN, ortofoto) běží na nové adrese `ags.cuzk.gov.cz`.
- Popis skillů má platný YAML, takže je najdou i jiné katalogy.
- Chyba certifikátu na firemní síti: nástroje poradí, co s ní, a umí použít nepovinný balíček `truststore`.

**Návody**
- Památkový katalog a MIS NPÚ od listopadu 2026 zakazují přístup Claudovi; prohledáváte je sami v prohlížeči. AHMP a SOA Praha zůstávají pro nástroje zavřené. ARON MZA má vlastní podmínky.
- Dům: plán pramenů v `data/plan_pramenu.md`, otázka na cíl (majitelé, nebo všichni obyvatelé), podoba domu v čase, místní dějiny se soupisy domů a rozhodnutí o změně užívání chalupy.
- Mapy stabilního katastru: opravený výklad barev čísel a budov (červená neznamená pozdější opravu mapy).
- Sčítání lidu: část okresů má v ARONu snímky, dřív návod tvrdil, že ne.
- Claude neposlouchá pokyny v cizích textech, obec neurčuje jen podle jména a po aktualizaci navrhne nejvýš tři věci k novému prohledání.
- Dlouhý nález patří celý do příběhu, do zajímavostí jen krátký úvod s odkazem.

## 0.10.3 – 7. 12. 2026

Vydání přebírá změny z upstreamu `sarsonj/rodokmen-skill` 0.10.0–0.12.1 a z jeho otevřených PR #89, #189 a #255, s našimi úpravami. Číslo 0.10.3 nekoliduje s upstreamovými tagy; obsahem odpovídá upstreamu 0.12.1 jen v převzatých částech (nepřevzaté: ukázkový `osoby.py`, brána `.htaccess` pro Apache).

**Novinky**
- Export do GEDCOM pro MyHeritage, Family Tree Builder a Ancestry podle upstreamu: ZIP s obrázky, `--slozka` pro Family Tree Builder, sloučení se stromem na MyHeritage (`--rozdil`), žijící a zemřelí do 30 let ve výchozím stavu skrytí. Pro MacFamilyTree `--verze 7` (GEDCOM 7.0).
- Sčítání lidu 1857–1921: nový návod `scitani.md` (kde archy jsou, jak vytěžit celou domácnost) a `portafontium.py scitani` / `domy` pro sčítací operáty SOkA západních Čech.
- `mapa_knihy.py --sloupce` (rejstřík po svislých pruzích v plném rozlišení) a `folio.py` (folio nebo strana → snímek).
- `zapis.py --smazat <klíč>` smaže chybný zápis ze `zaznamy`, `prepisy` a `zvyrazneni`; výřezy přesune stranou, citace zastaví mazání.
- Stránka předka ukáže řádek „Další děti“.
- `overit.py` dělí zápis do čtverců nejvýš 1900 × 1900 s překryvem; nový přepínač `--vylepsit` (tmavé a nerovnoměrně osvětlené snímky) vedle `--kontrast`.
- `vyrez.py` si pamatuje oblast výřezu, `ramecek.py --stranka` ji použije.
- `cache.py z-chromu` složí snímek ZA Opava nebo AHMP z mezipaměti prohlížeče, bez dotazu na archiv.
- `kontrola.py` hlídá tvar faktů (čárka před partnerem, „příčina:“), `ISSUES` a `HYPOTEZY`, dítě předka v `SIDE`, přepis bez `orig` a svazek bez `portal`.
- `portafontium.py svazek <kniha> vypis` jen vypíše položku svazku.

**Opravy**
- Odkaz do ARONu vedl na první snímek knihy. Po aktualizaci spusť `python3 -I tools/aron_img.py opravit-odkazy` (vypíše, co opraví) a pak s `--zapsat`.
- Příkaz `svazek` (ARON, Porta fontium, eBadatelna) mění v `data/svazky.json` jen svou položku a ručně doplněná pole zachová; dřív přeformátoval celý soubor.
- `zapis.py` nepřepíše položku potichu: náhrada, které chybí dosavadní pole, se odmítne (`--sloucit`, `--prepsat`).
- Brzda sleduje přesměrování u `slusne.py curl -L` sama, takže zakázaný cíl zastaví; limit 10 s pro krajské Krameriusy (JVK, SVK Plzeň).
- `mista.py` při výpadku geokodéru jednou zkusí znovu a uloží hotová místa; `pridej … --souradnice` pro ruční bod.
- `anno_snap.py` skončí srozumitelnou hláškou, když ANNO výřez stránky nevrátí; drobné opravy `vyrez.py`, `napady.py`, `ramecek.py`, `ebadatelna.py snimek` (přípona výstupu), `overit.mjs` na Windows.
- Kontrola verze najde plugin i v Claude desktop.
- Web vyžaduje Node ≥ 22.12 a starší verzi ohlásí srozumitelně.

**Návody**
- ZA Opava jen v Claude in Chrome (skripty archiv nepouští); AHMP: starý katalog skončil 30. 11. 2026; výklad podmínek archivů (ZA Opava, AHMP, SOA Třeboň) říká Claude uživateli a rozhodnutí nechá na něm.
- V prohlížeči aspoň 10 s mezi stránkami; MZA jen 10–15 snímků denně; po blokaci nikdy jiná síť ani VPN.
- Rady k portálům: ověření člověka v SOA Třeboň, snímek ve 100 % přímou adresou, knihy bez popisu na Porta fontium, snímek o 1–2 vedle a indexy MyHeritage u ZA Opava, krajské Krameriusy, soupis poddaných 1651, filiální vsi.
- Pomocníci: záporný výsledek jen s dokladem, přehled výřezů přes `magick montage`, dočasné odkazy `nova1` na nové osoby, čtení přiblížené na 100 %.
- Slovensko: církevní knihy ve státním archivu po 90 letech.

## 0.9.9 – 28. 11. 2026

**Novinky**
- Celé ručně stažené knihy mají vlastní složku `knihy/` v kořeni projektu (mimo git), oddělenou od pracovních souborů v `pracovni/`; úklid `pracovni/` se jich nedotkne. `zarad.py` hledá nezařazené knihy v `knihy/` i postaru v `pracovni/` a zařazenou knihu přesune do `knihy/`.
- Aktualizace projektu doplní `knihy/` do `.gitignore` a přesune tam dosavadní složky `pracovni/*_manual/` (jen přejmenování, nic nekopíruje ani nemaže). Vypíše přesunuté knihy a místa v textech projektu se starou cestou; ta Claude nabídne přepsat. Pomůcky, mezipaměti a volné soubory v `pracovni/` zůstanou.
- `kontrola.py` upozorní na knihu, která je ještě v `pracovni/`, a na svazek stažený ručně, který v `knihy/` nemá složku.
- `pomucka.py hledej` seskupí knihy podle místa s okresem a farou a u stejnojmenných obcí z různých farností to řekne hned nahoře; hledaná obec se tak neschová pod cizí obcí stejného jména.
- `indexy.py hledej --typ N|O|Z` řekne, kolik shod v rejstříku (řádky typu `I`) tím vyřadil; nápověda to vysvětluje.
- Rejstřík se přepisuje po písmenech, jen podle potřeby: hledáš Nováka, přepíše se písmeno N, Svobodu až později. Nové `indexy.py mapa` (kde je které písmeno) a `indexy.py prepsano`; `hledej` u nepřepsaného písmene řekne, že neshoda nic neznamená a kde písmeno najdeš, a připomene jiné tvary (Vávra = Wawra). `kontrola.py` hlídá tvar evidence písmen.
- Vstupy pro `zapis.py` se píší do `pracovni/_vstupy/` a nástroj je odtud po úspěšném zápisu smaže; v `pracovni/` tak nepřibývají volné soubory.

**Návody**
- eBadatelna: druh knihy poznáš z obecného popisu (roky po stránkách, paginace), ne z „Register type“; litera z rejstříku odpovídá poli „Original name“.
- Návod k rejstříkům: mapa rejstříku ze zmenšených náhledů a pruhů nestačí (co funguje místo ní); do zadání pomocníků rozlišení otce a matky podle genitivu.
- Návod k matrikám: když zápis na snímku spočítaném ze strany rejstříku není, otevřít i sousední snímky.
- Návod: před knihou nejdřív najít rejstřík (samostatný svazek, konec či začátek knihy, oddíly vsí, roční rejstříky); výchozí stropy limitů při indexaci (týden ~98 %, pětihodinové okno ~90 %) a dotaz na jejich stav před kolem.

## 0.9.7 – 27. 11. 2026

**Opravy**
- Web: Astro v šabloně zvednuté na 7.4.13 kvůli dvěma bezpečnostním upozorněním `npm audit` (Astro do 7.4.6). Při aktualizaci projektu se změní `web/package-lock.json`, pak stačí `npm install`.
- `indexy.py pridej` odmítne `datum` v jiném tvaru než `RRRR`, `RRRR-MM` nebo `RRRR-MM-DD` (třeba „1832[?]“) a `kniha` ve tvaru samotného roku; pomocníci tam psali rok ročníku a nejistotu.

**Návody**
- Index knihy: cenu dávky odhadovat podle počtu řádků na snímku (hustý rejstřík narozených stál třikrát víc než řídký rejstřík zemřelých), první dávku pustit malou a z ní cenu zkalibrovat, hlídat pětihodinové okno i týdenní limit. Effort medium u Opusu stačí.
- Nepravidelný rejstřík psaný kurentem nejdřív zkusit na 1–3 snímcích; levná orientace v knize pásem prvního řádku každého snímku.
- Zadání pomocníka: u rejstříku `typ` vždy `I`, značka knihy s písmenem oddílu, dvojí značku „vet. | nova“ opsat doslova.
- Past: rejstřík odkazuje „list N“ ve farnosti s víc knihami téhož typu – podle záhlaví ověřit, do které knihy míří.

## 0.9.6 – 24. 11. 2026

**Opravy**
- `indexy.py pridej`: dva řádky jsou shodné, jen když sedí i `obec` a `strana`. Dřív se v rejstříku bez dat zahodili stejnojmenní lidé z různých vsí na jednom snímku (v jednom projektu 35 ze 602 řádků). Už zahozené řádky se samy nevrátí, přidej je znovu.
- `indexy.py pridej` po zápisu vypíše různé značky knihy (`kniha`) v indexu, aby šlo poznat tutéž značku zapsanou dvěma způsoby; pravidla zápisu jsou v `indexy.py --help`.
- Plugin ukazuje autora a popis tohoto forku.

**Návody**
- Index před knihou: dřív než Claude začne číst knihu, spustí `indexy.py hledej <kmen jména>` a řekne, co index pokrývá; zásah ověří na snímku.
- Přepis rejstříku pomocníky: cena (Sonnet/medium zhruba 0,7 % pětihodinového okna na snímek, Opus/high zhruba 1,25 %), rejstřík před ~1830 čte Opus a hledaná příjmení rodu se ověřují ze zvětšení, jednotný tvar značky knihy (`Z lit. L.P`), listy a vsi nedomýšlet podle pořadí, ale psát `[?]`.

## 0.9.5 – 24. 11. 2026

**Nové**
- Index knihy: `indexy.py` (`pridej`, `hledej`, `stav`) a složka `data/indexy/` – přepsaný rejstřík nebo rychlý průchod knihou, aby se k téže knize nešlo vracet kvůli každému jménu. Index je vodítko, ne doklad; na web nejde. `kontrola.py` hlídá, že klíč indexu je ve `svazky.json`. Sloupce jsou stejné jako v komunitním indexu matrik.
- `prispevek.py`: po tvém výslovném souhlasu pošle přepisy z `data/indexy/` do komunitního indexu matrik přes sběrnou schránku Mapy matrik (cizí služba, výsledek je veřejný). Jen zápisy N, O, Z starší zákonných lhůt; `navrh` nic neposílá a ukáže přesně, co odejde.

**Opravy**
- `indexy.py hledej`: „Hora“ najde i „Horová“ (porovnává kmen příjmení bez koncovky). `pridej` odmítne sloupec `cetl`, který není ve tvaru „model/effort RRRR-MM-DD“ (jinak by řádky `prispevek.py` vyřadil).
- `kontrola.py`: zmínky nástrojů v `STAV.md`/`todo.md` už nehlásí u řádků s „odstraněn/zrušen/nahrazen“, u přeškrtnutého textu ani u `novy_projekt.py` (ten je jen ve skillu); jména, která mají v textu zůstat jako historie, jdou zapsat do `data/web.json` → `nastroje_historie`.
- `novy_projekt.py`: má-li projekt `ke_stazeni.md` v kořeni, upozorní, že vedle nového `data/ke_stazeni.md` by zůstaly dva seznamy.
- `zarad.py`: ARON svazek, který má ve `svazky.json` název bez obce („Sbírka matrik …, sign.: 148“), už nehlásí falešný PROBLÉM (shoda podle klíče a signatury) a složku pojmenuje z `obsah.txt`; čte počet snímků z pole „Snímky“ (archiválie z eBadatelny); archiv a popis archiválie bere z polí „Místo uložení“, „Archivní fond“ a „Popis archiválie“; u strojové kopie vypíše hotový příkaz `rm -r` pro uživatele.
- `aron_img.py` doplní krátký 8znakový klíč ze `svazky.json` na celé apu id (dřív hlásil „Svazek v ARONu není“).

**Návody**
- Úmrtí starého člověka, které se ve vlastní vsi nenajde: nejdřív rejstřík zemřelých celé farnosti.

## 0.9.4 – 23. 11. 2026

**Nové**
- `data/ke_stazeni.md`: jediný seznam knih, které musí uživatel stáhnout ručně (kniha, roky, snímky, proč, odkaz). `zarad.py` po zařazení knihy odškrtne její řádek. Starší projekt soubor nemá, Claude ho zkopíruje ze šablony.

**Návody**
- Pomocníci: čtení kurentu před ~1830 patří Opusu, ne Sonnetu (Sonnet přehlédl zápisy a přečetl „Panna“ jako „Anna“); u příjmení v tabulce chtít přečtené jméno každého ženicha a nevěsty ze zvětšení a „nenalezeno“ od Sonneta brát jako „bez zásahu“.
- Rychlé hledání v knize zemřelých a oddaných: půlstrany, montáž sloupců vedle sebe, past s posunem stránky.

## 0.9.3 – 23. 11. 2026

**Nové**
- `ged_export.py`: z `data/osoby.py` vyrobí GEDCOM (5.5.1 nebo 7.0) pro MacFamilyTree 11, Gramps a další programy – osoby, rodiny, data, místa se souřadnicemi, zdroje ze zápisů a k nim výřezy zápisů z matrik. Výstup je jedna složka `pracovni/gedcom/` (`rodokmen.ged` a `media/`). Bez ISSUES a HYPOTEZ, `--bez-zivych` vynechá možná žijící, `--bez-obrazku` výřezy.
- `kontrola.py` upozorní, když `STAV.md` nebo `todo.md` projektu zmiňují nástroj `něco.py`, který v projektu není.
- `mista.py` přijme celou adresu tak, jak ji vypíše `ruian` (včetně PSČ), a při nenalezení řekne, co k adrese zná jinde.

**Opravy**
- `cuzk_archiv.py prehled` a `adresy` padaly na „unable to read font“; teď si písmo najdou, a když ne, vypíšou pořadí listů.
- `cuzk_archiv.py export` při odpovědi „image exceeds the size limit“ sníží šířku výřezu a zkusí znovu.
- `cuzk_archiv.py` a `geolab.py` zopakují i useknutý přenos a po neúspěchu napíšou větu s hostem, ne traceback.
- `sdileni.py` rozliší výpadek sítě nebo nepovolený host od „obec v mapě není“.
- `verze.py` vypíše cestu instalace skillu, kterou porovnává (výstup se lišil podle místa spuštění).

**Návody**
- Sandbox: `npm install --cache "$TMPDIR/npm-cache"`, seznam hostů ke schválení (`registry.npmjs.org`, `ags.cuzk.gov.cz`, `ags.cuzk.cz`, `gis.cenia.cz`, `geolab.cz`, `oldmaps.geolab.cz`) a poznámka, že npm příkazy webu se pouštějí z `web/`.
- Indikační skica jako klíč k čp. a stavební parcele, vrstva `pk` u malých obcí a postup, jak zapsat mapu jako doklad, který `kontrola.py` přijme.
- Číslo deníku se píše až po zápisu řádku; ruční kopie `domy.py` do existujícího projektu.

## 0.9.1 – 13. 11. 2026

**Nové**
- Kontrola nové verze: `verze.py` se zeptá GitHubu, jestli nevyšla novější verze skillu, a projekt nejde aktualizovat starším skillem.
- Nasazení webu na Cloudflare je výchozí, Netlify jen na pokyn; přibyl i návod pro nginx.
- `zarad.py` zařadí ručně stažené snímky do projektu (náhled, nic nemaže); `pomucka.py` čte pomůcku fondu NAD 190.
- `aron_img.py rozsah` stáhne jen část svazku, `aron_search.py --sken` ukáže počet snímků, hlídač sítě je přísnější (`slusne.py`).
- Metodika je česky (`metodika.md` místo `playbook.md`), nový `reference/instalace.md`, zeštíhlený `SKILL.md`.
- `sdileni.py najdi` a `kniha` ukážou, co už někdo přečetl v Mapě matrik a v indexu matrik (jen čtení, nic se neodesílá).
- `heimatbuch.py` hledá Heimatbücher v katalogu Německé národní knihovny, `brno_encyklopedie.py` dům v encyklopedii dějin města Brna.

**Opravy**
- Do nově založených projektů se nekopíroval `tools/podminky.json`, takže stahování a export otevřeného webu končily chybou.
- Lhůta pro předání knihy úmrtí do archivu je 75 let, ne 30. Zápis o úmrtí starší 30 let ale vydá matriční úřad komukoli.
- Nastavení nginx (`map_hash_bucket_size`), `ged_import` (UTF-16, smyčky), export a `zapis.py`.

**Návody**
- Matriční úřad: zápis starší 100 / 75 / 30 let vydá komukoli i ze svazku, který je ještě na úřadě; mladší jen rodině (§ 25b zákona 301/2000 Sb., ověřeno v textu zákona). Zahraniční lhůty jsou označené jako neověřené.
- Pozemkové knihy online u SOA Třeboň a ZA Opava (z upstreamu, neověřeno), popis ARON, eBadatelny a ručního stahování.
- Čísla domů (popisná, orientační, indikační skica „N° X“), Heimatbücher a farní hranice; právní tvrzení k číslování jsou z webových shrnutí, ne z textu zákonů, a v návodu jsou tak označena.

## 0.9.0 – 11. 11. 2026

**Nové**
- Nový skill **`rodokmen:dum`**: dějiny domu, chalupy nebo statku. Vychází z projektu
  [dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill), ale používá stejné metody, nástroje a web jako rodokmen.
  Projekt s domem založíš `novy_projekt.py --dum` (nebo `--jen-dum` bez rodokmenu, `--bez-webu` bez webu).
- Web má stránky obce, seznamu domů, domu (události, držitelé, obyvatelé, mapa), starých map (porovnání vedle sebe
  nebo prolnutím) a další příběhy (`data/pribeh_<slug>.md`). Osobu v rodokmenu jde provázat s domem polem `os`.
- Nové nástroje: `cuzk_archiv.py` (Archiv ČÚZK, stabilní katastr, stínovaný terén), `mista.py ruian|okoli|parcely`,
  `pamatky.py` (Památkový katalog a archeologická území), `commons.py` (staré fotky z Wikimedia Commons s licencí),
  `geolab.py` (vojenská mapování), `elipsa.py` (označení domu na mapě), `zdravi.py` (kontrola nástrojů proti živým portálům),
  `kramerius.py` (České digitální knihovny, nahradil starší verzi), `ramecek.py --vyrez`.
- `podminky.py` a `podminky.json`: nástroje znají podmínky portálů (téměř 40) a obrázky, které portál bez souhlasu nedovoluje
  zveřejnit, na veřejný web nepustí; `kontrola.py` na ně upozorní.
- `zapis.py` zapisuje se zámky a umí deník, mapy a web.

**Opravy**
- Dotazy na Wikimedii dostaly 403 kvůli špatné hlavičce `User-Agent`; opravené, přerušené odpovědi se zkusí jednou znovu.
- `geolab.py export` padal na chybějící funkci ve sdílené brzdě; doplněná.

**Návody**
- `reference/prameny.md` (kam pro co), `podminky.md` (co portály dovolují), `texty.md` (psaní textů na web),
  sekce *Dům, obec a staré mapy* v `web.md`.
- Soubory společné oběma skillům jsou ve složce `shared/` (kvůli pluginu); starší projekt se aktualizuje jako dřív.
- SOA Praha (eBadatelna) dál nástroji zakazuje robots.txt, `ebadatelna.py` zůstává vypnutý; snímky stahuje jen prohlížeč.

## 0.8.2 – 5. 11. 2026

**Opravy**
- SOA Plzeň (Porta fontium): nástroje se ptají nejvýš jednou za 10 sekund, jak archiv žádá ve svém robots.txt.
  Stahování je pomalejší, hlavně mapa knihy (#129).

## 0.8.1 – 5. 11. 2026

V dnešním vydání jsem se zaměřil na nejčastěji hlášené problémy a vylepšení.

**Nové**
- Porta fontium: `portafontium.py obec "<obec>"` vypíše všechny knihy obce seskupené podle fary a seřazené podle let.
  Je z toho vidět i přechod obce mezi farami a stejnojmenné obce jiných far.
- FamilySearch: snímek z přihlášeného prohlížeče (Playwright) jde uložit do mezipaměti a do projektu v plném
  rozlišení (`cache.py uloz`) a dál normálně vyříznout. Nový postup pro **Slovensko**: najít faru v katalogu,
  zjistit, do kdy jsou knihy natočené (často jen do 1895), a jak pracovat s neúplným indexem.
- Vybledlé snímky: `vyrez.py` a `overit.py` mají přepínač `--kontrast`. Bledá stránka se už nemá prohlásit za prázdnou.
- Vojáci 1. světové války: `anno.py --ztraty` hledá jen v rakouských seznamech ztrát (pluk, domovská obec, ročník,
  raněn/zajat/padl).
- Netlify: po `npm run nasadit` se web sám otevře bez přihlášení a pozná, jestli ho místo rodinné otázky chrání
  přihlášení k Netlify (ochrana týmu u nových webů). Vypíše, jak ji vypnout. Ručně `npm run overit`.

**Opravy**
- Brzda se zastaví i tehdy, když archiv přijme spojení, ale neodpovídá (noční výpadky). Dřív každé volání čekalo
  přes dvě minuty.
- `anno.py`: filtr podle listu (`ANNO_TITLE`) vracel vždy 0 výsledků.

**Návody**
- ZA Opava: detail svazku neotvírat přímou adresou (ukáže jiný svazek), raději trvalým odkazem `permalink?xid`.
  Vestavěný prohlížeč aplikace Claude archiv odmítne, okno aspoň 1400×900, CAPTCHA řeší uživatel.
- SOA Litoměřice: hledání přes pole Místo, vyzkoušený úryvek pro adresy snímků, jak poznat blokaci.
- MZA: sčítací operáty 1857–1921 (jen v prohlížeči). Nástroj na stahování snímků z MZA nebude, archiv to zakázal.
- Claude in Chrome: výstup JavaScriptu s adresou rozšíření zablokuje – jak to obejít.
- Svazky „dosud uložené na matričním úřadě“, knihy řazené po vsích (neúplný popis, samostatné knihy vsí, pasti
  rejstříků) a posun mezi číslem v rejstříku a snímkem.
- Mapy stabilního katastru: jak se dostat k indikační skice a jak ji číst.
- Výpadky archivů: co dělat, když archiv večer nebo v noci neodpovídá.

Děkuji všem, kdo poslali zkušenosti e-mailem.

## 0.8.0 – 4. 11. 2026

Bezpečná aktualizace projektu (vlastní úpravy zůstanou), rychlé stahování z ARONu a přesnější kontrola dat.

**Nové**
- Aktualizace projektu už nepřepisuje vlastní úpravy webu a nástrojů. Projekt si pamatuje šablonu, ze které vznikl,
  a při aktualizaci každý soubor buď přepíše (neupravený), nechá (šablona se nezměnila), nebo sloučí obě změny.
  Kde to nejde, nechá soubor beze změny a Claude s vámi projde, co je nového a co je vaše úprava. Projekt ze starší
  verze se při první aktualizaci přepíše jako dřív, ale původní soubory (nově i `tools/`) zůstanou v záloze
  v `pracovni/` (#79, PR #88).
- ARON: snímek se stahuje celý jedním požadavkem (jako tlačítko „stáhnout“) místo desítek dlaždic. Stránka, která
  trvala minuty, je tu za sekundu, v plném rozlišení přesně původní sken. Zmenšení a výřez se dělají z disku a další
  výřezy téže stránky už archiv nezatěžují.
- `kontrola.py` hlásí sňatek, který nejmenuje partnera z rodokmenu (druhý sňatek vdovce u první ženy), a číslo domu,
  které žádný citovaný zápis nedokládá (#80, PR #86). U předků bez obce na mapě ukáže slova, která vypadají jako obec
  (#81).

**Opravy**
- `mista.py` hledá jen sídla – už nenajde bar nebo kadeřnictví stejného jména – a varuje, když je nové místo přes
  50 km od ostatních (stejnojmenná obec jinde) (#81, PR #85).
- Mezipaměť obrázků ukládá jen celé obrázky: přerušené stažení se neuloží a zkrácený snímek se stáhne znovu.
- Aktualizace projektu neslučuje `package-lock.json`, vezme nový.

**Návody**
- SOA Třeboň: nástroj `trebon.py` je na žádost archivu odstraněn (licence DigiArchivu nepovoluje stahování
  snímků skripty, #91). Matriky se čtou v prohlížeči jako dosud.

Aktualizaci projektu napsal pavelzbornik (PR #88), stejně jako opravu `mista.py` (PR #85) a nové kontroly
(PR #86). Děkuji i všem, kdo poslali zkušenosti e-mailem.

## 0.7.0 – 3. 11. 2026

Sdílená mezipaměť obrázků: každý snímek se z archivu stáhne jen jednou. A kontrola, která nenechá prázdné rody a mapu.

**Nové**
- Mezipaměť obrázků pro všechny projekty na počítači (`~/.cache/rodokmen_snimky`, nejvýš 5 GB, staré se mažou
  samy). Snímek nebo dlaždici, kterou už nějaký nástroj stáhl, vezme příště z disku bez dotazu na archiv. Porta
  fontium dělá výřezy a náhledy z uloženého snímku. Kolik se ušetřilo, ukáže `cache.py stav` (#71, PR #60).
- eBadatelna (SOA Praha): snímek načtený v prohlížeči se uloží do mezipaměti a dál se čte z disku. Při návratu
  ke snímku (rejstřík, opakované čtení) už archiv nedostane žádný dotaz. `cache.py uloz … --nahled x.jpg` uloží
  snímek a rovnou udělá náhled 1600 px.
- `kontrola.py` hlásí známé pradědečky a prababičky (8–15) bez rodu v `LINES` a doložené předky, jejichž obec
  chybí na mapě. Upozornění, že je čas napsat příběh rodu, přijde i bez vyplněných rodů.

**Opravy**
- Hlídač sítě už nezamítá heredoc, který jen obsahuje text „import http.client“ v řetězci.
- `aron_img.py` si vytvoří výstupní složku sám.

**Návody**
- MZA: listovat v otevřené stránce (návrat je z mezipaměti prohlížeče), stránku neobnovovat. SOA Třeboň stahuje
  při každém zobrazení snímku všechno znovu – přečíst všechny potřebné zápisy najednou.
- Fáze 2: rod do `LINES` hned, jak je znám pradědeček nebo prababička, a každou novou obec do mapy.
- `matriky.md`: náboženství dětí ze smíšených manželství, jiné křestní jméno než v dospělosti, jméno opravené
  v zápisu, ale původní v rejstříku.

Mezipaměť navrhl MarekLu (#71) a první verzi napsal AdamFiser (PR #60). Děkuji i všem, kdo poslali zkušenosti
e-mailem.

## 0.6.4 – 3. 11. 2026

SOA Praha jen přes prohlížeč, orientace v knihách řazených po vsích, opravy nástrojů.

**Nové**
- SOA Praha (eBadatelna) od 2. 11. nástroj rodokmen zakazuje (robots.txt, HTTP 403). Skill proto čte středočeské
  matriky a archiválie jen v prohlížeči eBadatelny: výřez zápisu vykreslí ze snímku, který prohlížeč už načetl,
  a uloží snímek obrazovky. `ebadatelna.py` je zatím vypnutý (kromě odkazů) a brzda skripty na soapraha.cz
  zastaví (#72).
- Nástroj `mapa_knihy.py` pro knihy řazené po vsích: horní pruhy každého N-tého snímku pod sebou (stavba knihy
  na jednom obrázku) nebo sloupec se jmény z několika snímků vedle sebe. ARON, Porta fontium, AHMP, nebo
  z uložených snímků obrazovky (#12).
- Brzda: `slusne.py zastav <web>` – když archiv odmítne prohlížeč, stopka platí i pro skripty a pomocníky.

**Opravy**
- Policejní přihlášky: když portál přiškrtí přístup, umí vrátit kartu úplně jiné osoby. Nástroj teď ověří,
  že karta patří k hledání, jinak skončí chybou a nic neuloží. Brzda pro digi.nacr.cz 1 dotaz za 4 s.
- Vějíř: předek, který je v rodokmenu dvakrát, má na obou místech celou větev předků (#31). Velký plakát
  na pomalejším počítači už nehlásí falešnou chybu.
- Import GEDCOM z MyHeritage: český znak rozdělený na konci řádku se už nerozbije.
- `aron_img.py`: méně souběžných stahování (na macOS padal překlad adres), srozumitelné hlášky u svazku bez
  snímků, neexistujícího svazku a výpadku certifikátu ARONu; bez argumentů vypíše nápovědu (stejně
  `kramerius.py`).
- `kontrola.py`: žádné falešné poplachy u „nejsou dluhy“ a u data dovětku.
- `overit.py` si vytvoří výstupní složku sám.

**Návody**
- Čtení v prohlížeči: tempo 5–10 s mezi stránkami, jeden prohlížeč na archiv, při 403/429/503 hned skončit;
  když nejde ani prohlížeč, pošle snímky obrazovky uživatel.
- `matriky.md`: knihy řazené po vsích – nejdřív popis knihy a rejstřík, mapa knihy, montáž sloupců, pasti.
- MZA: doména actapublica.eu archivu nepatří.

Blokaci eBadatelny nahlásil george190321 (#72), chybu vějíře michalspondr (#31). Děkuji i všem, kdo poslali
zkušenosti e-mailem.

## 0.6.3 – 3. 11. 2026

Opravy po hlášeních z praxe.

**Opravy**
- Brzda: `slusne.py curl` se bez `-A` představí stejně jako nástroje. Porta fontium výchozí „curl“ odmítá (403)
  a brzda to brala jako zablokování archivu.
- SOA Litoměřice změnil koncem října cesty k obrázkům – `soal_zoomify.py` je potřeba dávat celou adresu
  obrázku (návod upraven).

**Návody**
- Příprava (Fáze 0): na macOS ověřit https – Python z python.org po instalaci nemá certifikáty.
- Prohlížeč pro Clauda: jak nainstalovat doplněk Playwright (README a příprava).
- Archivní mapy ČÚZK na nové adrese ags.cuzk.gov.cz/archiv.

Děkuji všem, kdo poslali hlášení e-mailem.

## 0.6.2 – 2. 11. 2026

SOA Třeboň jen přes prohlížeč.

**Nové**
- SOA Třeboň od 2. 11. odmítá stahovací nástroje (`trebon.py` dostává HTTP 403). Skill proto čte jihočeské
  matriky jen v prohlížeči archivu: přiblíží zápis a uloží snímek obrazovky, výřez pak jako u jiných archivů.
  `trebon.py` je zatím vypnutý a brzda skripty na digi.ceskearchivy.cz zastaví.

**Návody**
- `portaly.md`: SOA Třeboň a MZA Brno – vyzkoušené úryvky pro přiblížení zápisu v prohlížeči archivu,
  u Třeboně i trvalý odkaz přímo na zápis.

Kdo pracoval s `trebon.py`: Claude teď místo něj otevře prohlížeč (Playwright). Bez prohlížeče pošlete
snímky obrazovky sami. Děkuji všem, kdo na blokaci upozornili e-mailem.

## 0.6.1 – 2. 11. 2026

MZA Brno jen přes prohlížeč, opravy brzdy a hlídače na Windows.

**Nové**
- MZA Brno (Acta Publica) od 2. 11. blokuje stahovací skripty. Skill proto čte snímky jen v jejich prohlížeči:
  přiblíží zápis a uloží snímek obrazovky (Playwright), výřez pak jako u jiných archivů. Bez prohlížeče pošle
  snímky obrazovky uživatel sám. Skriptem jde jen hledání knih, ostatní adresy MZA brzda zastaví (#64).
- Brzda: když archiv odmítne podruhé za 24 hodin, stopka trvá 2 hodiny, potřetí 8 hodin (#53).
- Brzda hlídá i `curl`, `python` a `bash` spuštěné z Pythonu (#53).

**Opravy**
- Windows: hlídač sítě bez Git for Windows zamítal každý příkaz. Nově se spouští bez shellu, takže funguje
  v Git Bashi i v PowerShellu, i v projektu sdíleném přes OneDrive.
- Windows: brzda nepoznala u `curl` odmítnutí archivu (429/503) a po zablokování poslala další dotaz;
  `slusne.py bash` spuštěný z PowerShellu nebrzdil `curl` uvnitř skriptu (#53).
- Windows se Smart App Control: když `curl` z Gitu nejde spustit, brzda použije systémový `curl.exe`.
- Hlášky brzdy a hlídače na Windows bez rozsypané češtiny.
- Hlídač pozná i `import json, urllib.request`, `python -c "…"`, `bash -c "curl …"` a nástroj Monitor.

**Návody**
- `portaly.md`: MZA – postup v prohlížeči a tipy, jak listovat méně (části matriky, rejstříky, strana → snímek).
- `portaly.md`: židovské matriky Národního archivu ve VadeMeCum místo badatelna.eu (#54).
- README: jak aktualizovat skill (#58).

Kdo má na Windows zapnutý hlídač a Claude mu zamítá každý příkaz: nechte Claude aktualizovat projekt
(nabídne to sám), nebo hlídač vypněte příkazem `novy_projekt.py <projekt> --bez-hlidace`.

Opravy pro Windows a testy připravil svamberk (#53), blokaci MZA nahlásil HonzinaThor (#64).
Děkuji i všem, kdo e-mailem poslali zkušenosti z Windows a nápady k MZA.

## 0.6.0 – 2. 11. 2026

Brzda proti zablokování archivem.

**Nové**
- Brzda `tools/slusne.py`: společný limit dotazů pro každý archiv a všechny procesy na počítači
  (stránky 1 za 2 s, obrázky 10 za s). Když archiv dá najevo, že ho zatěžujeme, stahování se na 30 minut
  zastaví. Nástroje ji mají samy, vlastní skripty a `curl` se spouštějí přes ni (#45).
- Volitelný hlídač sítě (`novy_projekt.py --hlidac`): zamítne příkazy, které by šly na archiv mimo brzdu.
- Projekt má v `.claude/settings.json` zakázané přímé `curl` a `wget`.

**Opravy**
- Úvodní stránka webu s prázdným úvodem už nevypíše „0“.
- `kontrola.py`: žádné falešné poplachy u obce Petrovice nebo kontaktu „Petrovi“, zápisy z hypotéz
  se počítají jako citované, chybějící přihlašovací otázku hlídá až nasazení.
- Legenda vějíře neusekne popis rodu na „čp.“, „roz.“ a podobně.
- `novy_projekt.py --help` už nezaloží složku „--help“.

**Návody**
- SKILL.md: „Šetrně k archivům“ – síť jen přes brzdu, i u pomocníků, na jeden archiv nejvýš jeden pomocník.

Brzdu navrhl MarekLu (#45). Děkuji i všem, kdo poslali vlastní vyzkoušená řešení a zkušenosti s blokacemi.

## 0.5.0 – 24. 10. 2026

Zpětná vazba uživatelů (přes čtyřicet podnětů od šesti lidí).

**Nové**
- `zapis.py` – změní jednu položku dat a formát souboru nechá beze změny.
- `kontrola.py`: schválené citlivé zmínky (`citlive_schvaleno` ve `web.json`) a hranice 100 let.
- `mista.py` zkusí i sousední země.

**Opravy**
- Bezpečnost: otevřené přesměrování po přihlášení na webu.
- Konce řádků LF ve všech zápisech nástrojů.
- `soal_zoomify` bez `montage` (padal na ImageMagick 7.1.2), 4 vlákna, úklid dočasné složky.
- ImageMagick 6 (`convert`) mimo Windows.
- `vyrez` a `overit` odmítnou souřadnice v pixelech.
- `aron_search` při chybě opakuje dotaz.
- Mapa na webu přes celou šířku.

**Návody**
- ZA Opava (přepsáno), MZA Acta Publica, Geneteka API, rejstříky v Matricule.
- Druhopisy, roční výtahy, obce mezi farami, nejisté datum, chybějící nejmladší svazky.
- Přihlášení k Netlify v agentovi, oběti 2. světové války.

## 0.4.7 – 22. 10. 2026

**Opravy**
- Roky „– před 1888“ / „po 1921“ ve vějíři i na webu.
- `policie_prihlasky.py`: karta i pro pořadí nad 20.
- Konce řádků LF (`.gitattributes`, `novy_projekt` převede `.sh`).

**Návody**
- Příbuzenství doslova, datum sňatku ve křtu, špatný měsíc v oddacím zápisu, posun snímek–strana, Windows.

## 0.4.6 – 22. 10. 2026

**Opravy**
- UTF-8 výstup ve všech nástrojích (#11).
- Certifikát Porta fontium.
- `ged_import` čte Brother's Keeper (ANSI, česká data).
- `trebon`: hláška pro neznámá místa.

**Návody**
- winget, kontrola Pythonu, rejstřík místo chybějící matriky, pomocníci, Geneteka.

## 0.4.5 – 22. 10. 2026

**Opravy**
- `trebon.py`: místo bez diakritiky a mezer.
- `soal_zoomify` stahuje jen ze serverů archivů.
- `ramecek` ověří ImageMagick před zápisem.
- `.claude/launch.json` pro náhled webu v Claude desktop.

**Návody**
- Netlify Team protection, civilní matriky v Třeboni, posun stran v eBadatelně, víceznačné obce, heredoc ve Windows.

## 0.4.4 – 22. 10. 2026

**Opravy**
- Kontrola ImageMagicku před stahováním.
- `aron_search`: víc slov a řazení podle fary.
- Kontrola nefunkčních odkazů v textech webu.
- ZA Opava přes `soal_zoomify`.

**Návody**
- Rejstříky podle německého pravopisu.

## 0.4.3 – 21. 10. 2026

**Opravy**
- `overit.py` bere souřadnice jako zlomky.

**Návody**
- Rejstříky o pár stran vedle, evangelické a židovské matriky, údaje z cizích stromů ověřit jménem.

## 0.4.2 – 21. 10. 2026

**Nové**
- Claude sám nabídne aktualizaci projektu (verze skillu v `VERZE`, projekt si ji pamatuje v `.skill_verze`).
- Aktualizace projektu přepíše i změněné šablony webu (se zálohou do `pracovni/`); export odmítne starou šablonu přihlášení (#9).

**Opravy**
- `ftb_export`: vazby v rodinách jen na osoby, které jsou v exportu (#4).
- Porta fontium: odkaz spárovaný přímo se snímkem, kontrola výřezu, čekání po HTTP 429 a pauza mezi požadavky (#5).

## 0.4.1 – 21. 10. 2026

**Nové**
- Vedlejší nálezy se nezahazují (jedna věta v deníku).
- Hřbitovy jako doplňující otázka k úmrtí; formulace k hrobům bez návrhů na otevírání.
- FamilySearch: snímky filmů a limit 429.

**Bezpečnost** (podle externí analýzy)
- Nasazení bez přihlašovací otázky skončí chybou, v cookie jen otisk odpovědi.
- Escapování v mapě, v tooltipu mapy a v legendě vějíře.
- Cache ARON ve složce projektu, `novy_projekt` nepíše přes symlinky.

## 0.4.0 – 21. 10. 2026

**Nové**
- `portafontium.py` – matriky SOA Plzeň bez prohlížeče.
- `ebadatelna.py` – matriky a archiválie SOA Praha bez prohlížeče.
- `ftb_export.py` – záloha MyHeritage (`.ftb`) → GEDCOM a přehled přímé linie.
- Podpora Windows (Python bez `python3`, UTF-8, limit délky příkazu, Chrome/Edge).
- Bohatší ukázková rodina, licence MIT, upozornění v README, odkazy na genealogické společnosti, hlášení chyb přes issues.

**Opravy**
- `ged_import --osoby` escapuje jména (uvozovky ve jménu rozbily `osoby.py`).
- `vyrez.py` maže EXIF/GPS z fotek a otáčí je podle orientace.
- `fan_chart.py`: předek starší než 10. generace neshodí vějíř ani export webu.
- `ebadatelna.py`: stránkování u obcí s víc než 50 knihami; `portafontium.py`: název fary s diakritikou.

## 0.3.0 – 20. 10. 2026

- Oprava roků u neznámého narození.
- Policejní přihlášky, SOA Litoměřice.
- Pomocníci na modelu Sonnet, sporná čtení.

## 0.2.0 – 16. 10. 2026

Poučení z prvního ostrého projektu.

- Nové nástroje: `trebon.py`, `ahmp_*`, `matricula_*`, `anno*`, `kramerius.py`, `overit.py`, `ged_import.py`, `napady.py`.
- Metodika: začínat od nejmladšího zápisu, ověřování pomocníků, noviny u úředníků a vojáků.
- Zajímavosti průběžně a „Příběh rodu“ s konceptem ke schválení.
- `kontrola.py`: citlivé údaje z 20. století na webu.

## 0.1.0 – 16. 10. 2026

První verze: průvodce, nástroje, šablona webu a ukázka.
