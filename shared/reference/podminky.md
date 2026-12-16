# Co se smí v archivech a mapových portálech

> Původ: převzato z vzoha/dejiny-domu-skill (skills/dejiny-domu/reference/podminky.md), commit bda6028, řádky Krameria (ČDK, UK, VKOL) z e1cd204; zúženo na portály, které naše nástroje používají; Porta fontium, SOA Praha, SOA Litoměřice, ZA Opava a Archiv hl. m. Prahy podle našich nástrojů a `slusne.py` (docs/decisions.md). Ostatní portály a text bez zkrácení najdeš v upstreamu. Portály a řádky přidané z 5c1715b: Slavné vily, encyklopedie měst, DNB (`heimatbuch.py`), GenWiki, Bundesarchiv, Bildarchiv Austria, Polona, SBC. Z eb7e19c: Památkový katalog a MIS NPÚ, ARON MZA, krajské Krameriusy, ortofota krajů a servery nových nástrojů, podmínky ověřené znovu (docs/decisions.md).

> **Upozornění:** Vycházím jen z veřejných zdrojů: podmínky portálů, badatelské řády, ceníky a zákaz pro roboty (soubor robots.txt). Stav 3. 11. 2026. Není to právní rada a nic z toho jsem zatím neověřil přímo u archivů. Podmínky se mění. Platí vždy aktuální znění na webu archivu nebo jeho písemná odpověď. Když si nejste jistí, zeptejte se archivu.

## Jak tabulku číst
**Čtení** říká, jak se AI dostane ke snímkům:
- **Nástroj:** skript skillu stahuje sám, pomalu.
- **Ručně:** snímky stáhnete nebo uložíte vy, AI je pak přečte. Ověření „nejsem robot“ řešíte vy.
- **Jen číst:** snímky se nesmí kopírovat. Čtete vy, AI poradí, co hledat a jak číst staré písmo.
- **V prohlížeči:** nástroj skillu archiv odmítá. AI čte v prohlížeči tempem člověka (snímek obrazovky přiblíženého zápisu), nebo snímky přečtete či pošlete vy. Že to podmínky dovolují, je výklad správce skillu, ne svolení archivu: rozhodujete vy.
- **Objednat:** snímky jen přes archiv nebo e-shop.

**Zákaz pro roboty (soubor robots.txt)** je pokyn pro vyhledávače a plošné stahovače. Nástroj skillu na váš konkrétní dotaz se chová jako vy při klikání: vezme jen to, co hledáte, pomalu a nic dvakrát. Proto ho samotný robots.txt nezastaví. Nástroje se představují jako **Claude-User** (robot Anthropicu, který stahuje na dotaz uživatele) a dodrží robots.txt, který Claude-User jmenuje. Zákaz pro ClaudeBota (sbírá web pro trénink modelů), Claude-SearchBota nebo GPTBota se dotazu uživatele netýká. Vždy ale platí podmínky portálu, které roboty nebo kopírování výslovně zakazují. Ověření „nejsem robot“ a blokace se nikdy neobcházejí.

Další sloupce: **Pro sebe** (rodina, nevýdělečný web), **Za peníze** (placené bádání pro někoho jiného), **Obrázky** (zveřejnit snímek nebo výřez), **Výsledky** (zveřejnit zjištění a vlastní přepis).

„Za peníze“ znamená: smíte zdroj při placené práci prohlížet a použít zjištění. Hodnoty: **ano** · **neřeší** (podmínky o tom mlčí) · **souhlas** (jen s písemným souhlasem, objednávkou nebo smlouvou; tak se chovejte i tam, kde je to nejasné) · **ne**.

Vždy uveďte archiv, fond, signaturu, číslo snímku a trvalý odkaz. Zjištění a vlastní přepis nikomu nepatří, proto jsou Výsledky všude „ano“. „Za peníze: ne“ omezuje, jak se k zápisu dostanete, ne co smíte se zjištěním dělat. Když stejný zápis získáte jinou cestou (badatelna, objednaný sken, souhlas archivu), přepis použijete i za peníze.

## Archivy
| Archiv | Čtení | Pro sebe | Za peníze | Obrázky | Výsledky | Poznámka |
|---|---|---|---|---|---|---|
| SOA Třeboň (DigiArchiv) | V prohlížeči | ano | jen prohlížet | souhlas | ano | Podmínky použití (Nápověda, kap. 2) omezují stahování snímků a využití AI. Správce skillu je vykládá jako zákaz stahování (skripty, dlaždice, export za uživatele), ne čtení v prohlížeči a snímku obrazovky přiblíženého zápisu tempem člověka; rozhoduje uživatel (reference/portaly.md, SOA Třeboň). Nástroj skillu archiv blokuje |
| SOA Plzeň (Porta fontium) | Nástroj (osobní bádání, brzda 10 s) | ano | **ne** | souhlas | ano | Podmínky skripty nezakazují (robots.txt: Crawl-delay 10 s). Popisy archiválií k nevýdělečným účelům s citací, snímky mimo portál jen podle § 92 autorského zákona. Za peníze jen badatelna nebo objednané skeny (ověřeno 5. 11. 2026, docs/decisions.md) |
| SOA Litoměřice | Nástroj (knihu najdete vy) | ano | neřeší | souhlas | ano | Zveřejnit jen se souhlasem. Knihu najdete vy v prohlížeči, snímky stáhne nástroj z obrázkového serveru (`soal_zoomify.py`). Po ~100 rychlých kliknutích blok na 30 minut |
| ZA Opava | V prohlížeči | ano | neřeší | souhlas | ano | Stejný portál jako Litoměřice, ale nástroje nepouští: robots.txt „Disallow: /“, ochrana proti robotům a obrázkový server od listopadu 2026 vrací skriptům 403/404 (slusne.py). Úvodní stránka říká, že aplikace není určena k automatizovanému prohlížení; správce skillu to vykládá jako zákaz hromadného stahování, ne čtení jednotlivých snímků tempem člověka, rozhoduje uživatel (reference/portaly.md, ZA Opava). Čte se v Claude in Chrome, ověření „nejsem robot“ řešíte vy |
| MZA Brno (Acta publica) | Ručně | ano | neřeší | souhlas | ano | Snímky nezveřejňovat a dál nevyužívat bez písemného souhlasu. Ověření řešíte vy |
| MZA Brno (ARON: pozemkové knihy, katastry, mapy a plány) | Ručně | ano | neřeší | souhlas | ano | Podmínky použití aplikace ARON (zveřejněné 20. 5. 2024): stránky jen k prohlížení, digitalizáty nepublikovat jakýmkoli způsobem bez písemného souhlasu vlastníka archiválií, souhlas přes badatelna@mza.cz. Skripty MZA nepouští, ARON čtete vy v prohlížeči. Přepis, zjištění a odkaz smíte (10. 12. 2026) |
| SOA Praha (eBadatelna) | V prohlížeči | ano | neřeší | neřeší | ano | Od 2. 11. 2026 robots.txt zakazuje nástroji rodokmen vše a server vrací 403: nástroj stojí (slusne.py). Matriky čti v prohlížeči eBadatelny |
| SOA Hradec Králové (ARON) | Nástroj | ano | neřeší | neřeší | ano | Stahovat jednotlivé snímky i celé knihy se smí. Archiv si stěžuje na AI boty, stahujte málo a pomalu |
| Národní archiv (policejní přihlášky, konskripce Prahy) | Nástroj | ano | neřeší | neřeší | ano | Jen zákaz v robots.txt, podmínky nenalezeny (8. 11. 2026). Nástroj hledá jen konkrétní osoby |
| Národní archivní portál (seznam fondů všech archivů) | Nástroj | ano | ano | — | ano | Jen popis fondů, snímky tu nejsou. Veřejná evidence ze zákona, robots.txt ani ověření nemá (8. 11. 2026) |
| Národní archiv (Digitální badatelna) | Ručně | ano | neřeší | souhlas | ano | Ověření „nejsem robot“ řešíte vy. Zveřejnit jen se souhlasem |
| Archiv hl. m. Prahy | V prohlížeči | ano | souhlas | souhlas | ano | Starý katalog (katalog.ahmp.cz) skončil 30. 11. 2026. Nový Archivní katalog (digi.ahmp.cz) má robots.txt „Disallow: /“, ochranu proti robotům a automatizaci zakazuje: nástroj skillu stojí (slusne.py). Čte se v Claude in Chrome jako u ZA Opava, platí tamní výklad (reference/portaly.md, AHMP). Obrázky: objednávka s účelem, užití zdarma, na web nejvýš 500 px s vodoznakem |
| FamilySearch | Ručně | ano | ano, pro klienta | souhlas | ano | Genealog smí bádat pro klienta a předat mu výsledek. Stahovat jen ručně, roboti zakázáni |
| Matricula | Ručně | ano | ne | nevýdělečně, beze změn | ano | České matriky tam nejsou |
| Kramerius NDK (knihy nedostupné na trhu, `dnnt.py`) | Jen číst | ano | **ne**, ani číst | ne | ano | Jen pro osobní potřebu registrovaných čtenářů z ČR; stahovat, ukládat a robotizovaně vytěžovat zakázáno (Všeobecné podmínky NDK-DNNT 4. 7. 2025, ověřeno 14. 12. 2026). `dnnt.py` neveřejné stránky nestahuje, jen hledá a dává úryvky z veřejného vyhledávání; čte uživatel sám. Za peníze si knihu půjčte v knihovně, fakta s citací pak smíte |
| Česká digitální knihovna (Krameria knihoven) | Nástroj | ano | souhlas | souhlas | ano | Hledá v Krameriích většiny knihoven najednou (`kramerius.py --knihovna`), ne všech: knihovny v Liberci, Českých Budějovicích, Plzni, Ostravě a na Vysočině mají vlastní řádky níž. Nástroj čte jen text veřejných děl; kniha neveřejná v NK bývá veřejná jinde. Sken patří knihovně uložení (MZK, UK, VKOL…), podmínky ČDK nenalezeny |
| Kramerius UK a VKOL (i přes Českou digitální knihovnu), veřejná díla | Ručně | ano | ano | ano, volné dílo s citací | ano | Podmínky užití obou knihoven omezují jen díla po přihlášení. Licence „public“ ještě neznamená volné dílo: ověřte autory v katalogu (`kramerius.py autori <uuid>`: data narození a úmrtí), volné je až 70 let po smrti posledního autora. Pak do zdroje „Kramerius, volné dílo“ a citace: název, rok, autor, knihovna, trvalý odkaz (10. 11. 2026) |
| Kramerius KVK Liberec (mimo Českou digitální knihovnu), veřejná díla | Nástroj | ano | souhlas | ano, volné dílo s citací | ano | Robots.txt nemá. Knihovní řád zpřístupňuje digitalizovaná volná díla na dálku (čl. 10) a získané informace dává jen pro osobní potřebu (čl. 8). Nástroj hledá a čte text veřejných stránek (`kramerius.py … --knihovna kvkli`). Obrázek jen volné dílo s ověřenými autory (`kramerius.py autori <uuid>`), jako u UK a VKOL (13. 12. 2026) |
| Kramerius JVK České Budějovice (mimo Českou digitální knihovnu), veřejná díla | Nástroj | ano | souhlas | ano, volné dílo s citací | ano | Robots.txt nemá, knihovní řád chce u on-line služeb jen dodržet autorská práva. Nástroj hledá a čte text veřejných stránek (`kramerius.py … --knihovna cbvk`). Obrázek jen volné dílo s ověřenými autory, jako u KVK (13. 12. 2026) |
| Web JVK České Budějovice (www.cbvk.cz) | Prohlížeč | ano | neřeší | souhlas | ano | Ochrana proti robotům pouští prohlížeč, nástroje ne. Knihovní řád (PDF) uložíte vy, AI ho přečte. Digitální knihovna viz Kramerius JVK (13. 12. 2026) |
| Kramerius Krajské knihovny Vysočiny (mimo Českou digitální knihovnu) | Nástroj | ano | souhlas | souhlas | ano | Robots.txt nemá. Knihovní řád (čl. 4.5) dovoluje elektronické zdroje jen nekomerčně a zakazuje soustavné stahování: nástroj hledá a čte jen jednotlivé nalezené stránky (`kramerius.py … --knihovna kkvhb`). Do výstupu zjištění s citací, obrázky jen se souhlasem knihovny (13. 12. 2026) |
| Kramerius SVK Plzeň (mimo Českou digitální knihovnu) | Nástroj | ano | souhlas | souhlas | ano | Robots.txt nemá. Knihovní řád (čl. 13) zakazuje systematicky stahovat celý obsah a dovoluje jen nekomerční užití: nástroj hledá a čte jen jednotlivé nalezené stránky (`kramerius.py … --knihovna svkpk`). Do výstupu zjištění s citací, obrázky jen se souhlasem knihovny (13. 12. 2026) |
| Kramerius MSVK Ostrava (mimo Českou digitální knihovnu) | Nástroj | ano | souhlas | souhlas | ano | Robots.txt nemá. Knihovní řád (čl. 5.5.5) dovoluje elektronické zdroje jen nekomerčně a zakazuje systematické kopírování: nástroj hledá a čte jen jednotlivé nalezené stránky (`kramerius.py … --knihovna svkos`). Do výstupu zjištění s citací, obrázky jen se souhlasem knihovny (13. 12. 2026) |
| ANNO (staré noviny, ÖNB) | Nástroj | ano | ano | ano | ano | Kromě skenů od Googlu |

## Mapy
| Zdroj | Čtení | Pro sebe | Za peníze | Obrázky | Výsledky | Poznámka |
|---|---|---|---|---|---|---|
| ÚAZK (stabilní katastr, mapy kolem 1830) | Nástroj | ano | ano | ano | ano | Zveřejnit lze bez souhlasu i poplatku (ceník ÚAZK). Badatelský řád sice komerční využití obecně zpoplatňuje, státní sazebník ale takový poplatek nemá. Uveďte „Ústřední archiv zeměměřictví a katastru“ a signaturu |
| ČÚZK, dnešní letecké snímky | Nástroj | ano | ano | ano | ano | Uveďte „ČÚZK, rok“ |
| ČÚZK, archivní letecké snímky | Nástroj jen pracovní náhled (`cuzk_archiv.py lms --nahled`), soubor objednat | ano | prohlížet ano, soubor souhlas | souhlas | ano | Prohlížení v aplikaci zdarma, popsat, co vidíte, smíte. Náhled z nástroje jen do `pracovni/` ke čtení, do PDF ani na web ne. Soubor 500 Kč a jen pro vlastní potřebu |
| ČÚZK, archivní ortofoto 1998–2023 (`ortofota.py`) | Nástroj | ano | ano | ano | ano | Otevřená data CC BY 4.0, uveďte „ČÚZK, rok snímku“ |
| Ortofota krajů (Jihočeský, Plzeňský, Jihomoravský, Zlínský) | Nástroj | ano | prohlížet ano | souhlas | ano | Licence k mapovým službám není zveřejněná (data GEODIS, TopGis, ČÚZK). Popsat, co je vidět, smíte; obrázek se souhlasem kraje |
| Letecké snímky 50. let (CENIA) | Nástroj | ano | ano | ano | ano | Uveďte celý zdroj: „Historická ortofotomapa ©CENIA 2010 a ©GEODIS BRNO, spol. s r.o. 2010, Podkladové letecké snímky poskytl VGHMÚř Dobruška, ©MO ČR 2009“ |
| III. vojenské mapování (geoportál CENIA) | Nástroj | ano | prohlížet ano | souhlas | ano | Stejný rozpor podmínek jako u II. mapování. Obrázek vezměte z ÚAZK |
| Indikační skici, Čechy (Národní archiv) | Ručně | ano | neřeší | souhlas | ano | Najdete je v aplikaci ČÚZK Archiv, patří ale Národnímu archivu |
| Indikační skici, Morava (MZA) | Ručně | ano | neřeší | souhlas | ano | Platí podmínky MZA |
| Památkový katalog NPÚ (seznam památek, `pamatky.py`) | Ručně | ano | ano | — | ano | robots.txt jmenuje Claude-User a zakazuje mu celý web (ověřeno 10. 12. 2026): katalog prohledáte vy v prohlížeči a AI pošlete, co jste našli. Otevřená data CC BY 4.0, citace „NPÚ, Památkový katalog, katalogové číslo …“. `pamatky.py uan` (geoportal NPÚ) dál běží |
| NPÚ MIS a Carmen (fotky, plány, průzkumy) | Ručně | ano | souhlas | souhlas | ano | robots.txt jmenuje Claude-User a zakazuje mu celý web (ověřeno 10. 12. 2026), Carmen navíc chrání ověření proti robotům. Fotky a plány jsou dílo NPÚ: zveřejnit jen se smlouvou, na web nejvýš 200×300 px nebo s vodoznakem, v tisku licence od 1 500 Kč. Kopie k neveřejnému užití se objednává |
| Slavné vily (slavnevily.cz) | Ručně | ano | neřeší | souhlas | ano | robots.txt hledání nezakazuje; fotky a texty z knih nakladatelství Foibos, jen fakta s citací (10. 11. 2026) |
| Encyklopedie dějin města Brna (`brno_encyklopedie.py`), Plzně a Ostravy | Nástroj (Brno), ručně | ano | neřeší | souhlas | ano | Podmínky užití neuvedeny, robots.txt nemá; fakta s citací ano, fotky a delší text se souhlasem muzea (10. 11. 2026) |
| Katalog Německé národní knihovny (SRU, `heimatbuch.py`, `kniha.py`) | Nástroj | ano | ano | — | ano | Zdarma a bez registrace, metadata CC0; `kniha.py` navíc jen zjistí, jestli je na d-nb.info naskenovaný obsah knihy (robots.txt nic nezakazuje, 13. 12. 2026). Jen popis knih; z knihy samé údaje s citací, fotky a delší text se souhlasem vydavatele (10. 11. 2026) |
| Knihovny.cz (souborný katalog českých knihoven, API, `kniha.py`) | Nástroj | ano | ano | — | ano | API portál sám nabízí bez registrace (Nástroje a materiály), robots.txt ho nezakazuje a chce 30 s mezi dotazy (nástroj čeká sám). Jen popis knih a knihovny, kde jsou; z knihy údaje s citací, fotky a delší text se souhlasem (13. 12. 2026) |
| Server UB Mannheim (modely Tesseractu, `ocr.py stahni`) | Nástroj | ano | neřeší | — | ano | Jen stažení jednoho modelu OCR po vašem souhlasu. robots.txt zakazuje vše obecně (`User-agent: *`), Claude-User nejmenuje; licence modelů neuvedená (13. 12. 2026). Model jde stáhnout i ručně |
| Databáze obětí (holocaust.cz, Institut Terezínské iniciativy, `obeti.py`) | Nástroj | ano, po souhlasu | neřeší | souhlas | ano | Citlivé údaje: při vstupu chce potvrzení podmínek (osobní odpovědnost, důstojné vzpomínání), potvrdí je uživatel sám v terminálu, nikdy Claude. robots.txt databázi nezakazuje. Jména, adresy, transporty a osudy s citací ano; dokumenty a fotky patří Národnímu archivu nebo dárcům, jen odkazem. Licenci CC BY-NC uvádí upstream, na webu jsem ji nenašel (13. 12. 2026) |
| Mapa matrik (ondrnovy.github.io, `sdileni.py`) | Nástroj | ano | ano | — | ano | Jen čtení orientačních bodů knih (bez snímků a jmen); cizí projekt bez záruky provozu (13. 11. 2026) |
| Index matrik (pe-pan.github.io, `sdileni.py`) | Nástroj | ano | ano | — | ano | Jen čtení přepisů zápisů; licence CC BY 4.0 jen podle návodu upstreamu, na stránce indexu neověřeno; zápis je vodítko, ne doklad (13. 11. 2026) |
| GenWiki (wiki-de.genealogy.net) | Ručně | ano | neřeší | neřeší | ano | Ochrana Anubis odmítá Claude-User, Claude neotevírá. Hledá uživatel (stránky `Bezirk …`, literatura, Heimatkreis a Ortsbetreuer) (10. 11. 2026) |
| Bundesarchiv, Digitales Bildarchiv | Ručně | ano | poplatek | poplatek | ano | Zdarma jen soukromě a na nekomerčním webu do 800 px, publikace s poplatkem (BKMBGebV); robots.txt nemá. Dar Bundesarchivu na Commons je CC BY-SA 3.0 DE (10. 11. 2026) |
| Bildarchiv Austria (ÖNB, fotky) | Ručně | ano | poplatek | poplatek | ano | Web picturemaxx bez API; snímky objednat podle Tarifordnung ÖNB. Pohlednice ÖNB viz AKON (10. 11. 2026) |
| Polona (Polská národní knihovna) | Ručně | ano | podle licence | podle licence | ano | Nástrojům odmítá spojení, Claude neotevírá; licence u objektu (10. 11. 2026) |
| Śląska Biblioteka Cyfrowa | Ručně | ano | podle licence | podle licence | ano | robots.txt zakazuje jen stahování ZIP; hledání jen v prohlížeči; licence u objektu (10. 11. 2026) |

## Jak se tím řídí nástroje skillu
- `tools/podminky.json` je stejná tabulka pro nástroje (zúžená na portály, které naše nástroje používají). `slusne.py` ji kontroluje před každým požadavkem: portál, který stahování nedovoluje, skončí hláškou „PODMÍNKY: …“ s návodem, jak dál. Hláškou „PODMÍNKY“ ani „OCHRANA“ neobcházej jiným nástrojem, curl ani prohlížečem řízeným skriptem.
- Pravidla platí i pro část webu (`vyjimky` podle adresy).
- `python3 -I tools/podminky.py <adresa>` vypíše pravidla pro portál; `python3 -I tools/podminky.py obrazky` vypíše výřezy, které potřebují souhlas archivu.
- Souhlas archivu zapiš k zápisu nebo mapě do pole `souhlas` (kdo a kdy). `vyrez.py` po uložení výřezu a `kontrola.py` upozorní na obrázek, který bez souhlasu nesmí na veřejný web; `export_web.py` ho do veřejného webu nezveřejní (jen otevřený web, ne za heslem).

## Koho se zeptat
Třeboň digi@ceskearchivy.cz · Litoměřice badatelna@soalitomerice.cz · Opava digibadatelna.podpora@zao.archives.cz · MZA podatelna@mza.cz · Kramerius MZK digitalniknihovna@mzk.cz · CENIA geoportal@cenia.gov.cz · Geolab bruna@geolab.cz · IPR Praha hribal@ipr.praha.eu

## Dále platí
- Kroniky, fotky a kresby z 20. století zveřejněte, jen když víte, že autor zemřel před víc než 70 lety, nebo máte souhlas dědiců.
- Žijící lidi a dnešní majitele zmiňujte jen s jejich souhlasem.
- I tam, kde smí nástroj, stahujte jen snímky k jednomu domu a pomalu.
