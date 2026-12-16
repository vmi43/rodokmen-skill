# Jak číst matriky – praktický návod

## Druhy knih
| Zkratka | Kniha | Co v ní je | Proč je cenná |
|---|---|---|---|
| **N** | narození (křty), *Liber natorum / baptisatorum*, *Geburtsbuch* | datum narození a křtu, dům (čp.), dítě, rodiče (od ~1784 i jejich rodiče a bydliště), kmotři, porodní bába | pohlaví, legitimita, rodiče matky → další generace |
| **O** | oddaní (sňatky), *Liber copulatorum*, *Trauungsbuch* | datum, dům, ženich a nevěsta (věk, stav, náboženství), jejich rodiče, svědci | **nejlepší první cíl** – otevírá dvě rodiny naráz |
| **Z** | zemřelí, *Liber defunctorum*, *Sterbebuch* | datum úmrtí a pohřbu, dům, jméno, věk, příčina | věk → odhad roku narození, stav (vdova po…) |
| **I** | index (rejstřík) k N/O/Z | jméno → datum / strana | rychlé hledání; **index bývá neúplný**, negativní výsledek v indexu nic nedokazuje – a „v rejstříku není“ ověř čtením po sloupcích (Čtení písma) |

Další prameny: sčítání lidu (1857–1921; celé domácnosti po domech, 1857 s rokem, od 1869 s datem a místem narození;
operáty 1930 jsou jen v Národním archivu a online nejsou – `scitani.md`), soupis poddaných 1651 (celé rodiny s věkem),
berní rula 1654 (jen hospodáři), gruntovní/pozemkové knihy (kdo vlastnil který dům – propojí generace přes dům),
vojenské záznamy, domovské listy, parte. Viz `portaly.md` a `metodika.md` (Prameny mimo ČR).

## Lhůty (zákon 301/2000 Sb.)
Do archivu (a tedy online) jde svazek, až od jeho **posledního** zápisu uplyne: narození **100 let**, sňatky **75**, úmrtí **75**
(§ 23 zákona 301/2000 Sb.).
Mladší knihy jsou na matričním úřadě. **Úřad ale počítá lhůtu u každého zápisu zvlášť** (§ 25b): zápis starší
100 / 75 / 30 let (narození / sňatek / úmrtí) vydá **komukoli** i ze svazku, který je ještě na úřadě, a dovolí do knihy
nahlédnout. Mladší zápis dostane osoba, které se týká, nebo člen rodiny (manžel, partner, rodiče, děti, sourozenci,
prarodiče, vnuci, pravnuci) s doložením příbuzenství. Žádej o **doslovný výpis** – na rozdíl od rodného či oddacího
listu obsahuje i okrajové poznámky. Stejné lhůty platí pro druhopisy a sbírku listin do roku 1958. Slovensko má jiná
pravidla (`metodika.md`, Prameny mimo ČR). Zapiš do `archivni_dotazy.md`.
(Ověřeno 2026-11-13 v úplném znění k 1. 1. 2025, zakonyprolidi.cz/cs/2000-301.)
Katalogy archivů uvádějí **i svazky, které jsou ještě na úřadě**: v detailu „Technická poznámka: MATRIKA JE DOSUD
ULOŽENA NA MATRIČNÍM ÚŘADĚ“, „Místo uložení: Obecní úřad X“ a 0 příloh (snímků). Tu poznámku přečti dřív, než hledáš
snímky; svazek rovnou zapiš do `archivni_dotazy.md` i s místem uložení (tam se píše o výpis). Zkus **samostatný rejstřík**
(I-N, I-O, I-Z) přes stejné roky – bývá online a dá aspoň datum a číslo domu. Uživateli řekni předem, že narození
zhruba po roce 1910 často online nebudou (kniha pokračuje za rok 1926, lhůta běží od posledního zápisu).

## Jak vypadá hledání v praxi
1. **Obec → farnost.** Malé vesnice patřily k faře v sousední obci; popis svazku vyjmenovává všechny obce farnosti.
   Hledej obec v popisu svazku (`aron_search.py "Obec"`), ne jen v názvu – a hledej i podle obce, ne jen podle fary
   z pozdějšího zápisu: obec mohla mít vlastní matriku (filiální kostel, lokálie), i když list vydala mateřská fara.
   Obec rozdělená mezi dvě fary má dvě řady knih, každou jen pro „svá“ čísla domů.
   Pozor i na opak: **kniha (hlavně zemřelých) mateřské fary nemusí zapisovat filiální vsi**, které měly vlastní
   hřbitov nebo vlastní knihu (příklad: fara Bělá pod Bezdězem, Z 1666–1728 – vsi jen 1666–67, dál jen město
   a předměstí). **Než knihu zemřelých procházíš celou, ověř na 3–4 vzorcích z různých desetiletí, jestli v ní
   hledaná ves vůbec je** – ušetří to desítky snímků. Když není, zjisti z popisu svazků, jestli má ves vlastní řadu
   knih, a zapiš do deníku, které vsi kniha pokrývá.
2. **Svazek podle roku a druhu.** Pozor na překryvy: jedna kniha pro více obcí, zvláštní knihy pro jednotlivé obce.
   **Druhopisy** (duplikáty pro děkanát nebo úřad, např. „T“ svazky v ZA Opava) mívají N, O a Z jednoho roku u sebe –
   hodí se, když originál chybí, je nečitelný nebo velký.
3. **Index, pak rejstřík, pak kniha.** Nejdřív `python3 -I tools/indexy.py hledej <kmen jména>` (viz *Index knihy* níž) a do odpovědi napiš, co index pokrývá. Není-li písmeno příjmení přepsané, najdi rejstřík (*Kde rejstřík hledat*) a přepiš to písmeno. Rejstřík řazený po písmenech a letech dá stránku/folio; snímek odhadni (snímek ≈ folio × 1 až 2) a dolaď.
   Když posun mezi foliem a snímkem v knize kolísá (knihy po vsích, vlepené listy), zapiš si ze 2–3 otevřených snímků
   dvojice snímek=folio a `python3 -I tools/folio.py 14=5r 31=13v 52=24r 20r` dopočítá snímek (`--pagina` pro strany).
   Starší rejstříky (18. stol.) občas ukazují o 1–4 strany vedle – když zápis na udané straně není, listuj kolem.
   Ani snímek spočítaný ze strany nemusí sedět: když na něm zápis není, otevři i sousední snímky (±1), než ho zamítneš.
   Posun „snímek – strana“ se v knize mění (vložené listy, chybějící strany) – přečti číslo strany na náhledu a dopočítej.
   **Posun nikdy nedomýšlej:** přečti „Pag./fol.“ na 2–3 snímcích, spočítej ho a teprve pak skoč (bývá +1, +2, ale i −19).
   U knih **dodatečně přefoliovaných** odkazuje rejstřík na původní ruční číslo listu (vpravo nahoře), ne na archivní
   foliaci. Farní rejstřík bývá společný pro víc obcí (sloupec obec) a folio pak platí v knize té obce.
   U starých far se vyplatí nejdřív najít **souhrnný index** přes víc desetiletí (např. N/O/Z 1636–1746) – dovede
   rychle až do 17. století. Rejstříky bývají podle **německého pravopisu**: česká jména na O a V hledej i pod W
   (Otava = Wotawa, Vávra = Wawra). Knihy pro více obcí bývají řazené po obcích, rejstřík na konci (viz níže).
   Velké fary mají rejstříky i jako **samostatné svazky** (např. rejstřík oddaných přes 300 let) – hledej je nejdřív.
   **Úmrtí starého člověka, které se ve vlastní vsi nenajde:** nepročítej další roky, otevři nejdřív **rejstřík zemřelých
   celé farnosti**. Výměnkář bývá zapsaný u příbuzných v sousední vsi téže farnosti (v jednom projektu: kniha jeho vsi, 18 let,
   bez zásahu; rejstřík farnosti ho našel hned a dal stranu i oddíl jiné obce). Rejstřík se může splést v měsíci – platí matrika.
   **Když matrika chybí** (není online nebo se nedochovala), zkus rejstřík – bývá vedený zvlášť a přežil i tam, kde kniha
   ne. Zápis v rejstříku dokládá datum, místo a otce; zapiš ho jako `prob` (opis, ne originál) a matriku zkus později.
4. **Bez indexu: listuj chronologicky** – ale nejdřív ověř, že kniha není řazená po vsích (níže). Odhadni pozici podle let na prvních a posledních snímcích svazku (půlení intervalu).
   Staré knihy svázané z **ročních výtahů** (Extractus, Consignatio, 18. stol.) nemusí jít po sobě a ročníky chybí;
   rok bývá jen v nadpisu výtahu. Než napíšeš „zápis tam není“, ověř hlavičky ročníků.
   **Nejisté datum** (číslice z pozdější poznámky): nejdřív projdi všechny možné roky v domovské farnosti, teprve pak
   okolní fary. (Skutečná chyba: „9?“ přečteno jako 97, prošlo se pět okolních far; sňatek byl doma o pět let dřív.)
5. **Přečti celý zápis**, pak se podívej i na okolí (dvojčata, další děti stejných rodičů).
6. **Sňatek se obvykle konal ve farnosti nevěsty** (v jejím bydlišti) – hledej ho nejdřív tam, pak ve faře ženicha.
   Nedaří se? Ve křtu dítěte bývá (Praha ~1880–1890) připsané datum a místo sňatku rodičů – ověř ho v oddaných.
7. **Rodina v katolické matrice chybí? Zkus evangelickou nebo židovskou.** Po toleranci (1781) vedly vlastní matriky
   evangelické sbory (a. v. i h. v.), jeden sbor pokrýval desítky obcí; v ARONu mají signatury „R …“ a `aron_search.py`
   je najde podle obce. Ve východních Čechách časté (Rychnovsko, Dobrušsko, Opočensko). Židovské matriky viz `portaly.md`.
   Ve 20. století (1920–1945) zkus i **civilní matriky** lidí bez vyznání u okresních úřadů (vyzkoušeno v SOA Třeboň, viz `portaly.md`).
   **Smíšená manželství:** od roku 1868 šli synové po otci a dcery po matce, pokud se rodiče nedohodli jinak.
   Před rokem 1868 byly při katolickém otci katolické všechny děti. Dceru evangelíka a katoličky proto hledej
   nejdřív v katolické matrice, syna v evangelické.

## Knihy řazené po vsích (časté 1784–1900, všechny archivy)
Venkovské fary vedly knihu často **po vsích**: každá ves má vlastní oddíl s vlastním stránkováním (foliací) a roky běží
jen uvnitř oddílu. Oddíly nejdou podle let, pokračují vzadu („ad pag. 70“, „vide reliquos pag.“) a oddíl jedné vsi bývá
až na konci knihy. Odhad snímku podle roku pak selže a „zápis tam není“ bývá omyl (skutečné chyby: prošel se jen oddíl
vsi a sňatek byl v oddílu městyse; ves měla oddíl až na snímcích 380–405).
1. **Popis knihy první:** eBadatelna „Obecný popis“ (rozvržení stran po vsích), MZA „Části matriky“, ARON „územní
   rozsah“, Porta fontium `info`. Přechody vsí mezi farami mívají mezery – zápis z mezery hledej v obou farách.
   Popis bývá **neúplný**: eBadatelna rozvržení ořízne asi na 250 znaků (konec chybí i na webu archivu), u jiných knih
   chybí úplně, i když je kniha po vsích řazená, a název vsi bývá zkomolený („Onšovec“ = Vonšovec). Úplný seznam vsí
   knihy je v poli **Lokality**; zbylé oddíly najdi mapou knihy (bod 3) podle čísel stran „Pag.“ a nadpisu vsi
   (bývá jen na první straně oddílu).
2. **Rejstřík fary:** uvádí ves (písmenem nebo „tom“ = kniha vsi, ne pořadí svazku) a **stranu uvnitř oddílu**, ne celé
   knihy. Snímek ≈ začátek oddílu + strana/2 (folio/2), dolaď podle čísla na snímku. Uvnitř písmene jde rejstřík podle let.
   Staré rejstříky odkazují často na **přeškrtnutá stará čísla** listů a rok s listem bývá posunutý o řádek proti jménu –
   čti i sousední položky a ověř na snímku. Na konci knih bývá i ručně psaný **rejstřík po obcích** (prohlédni poslední
   snímky). Dobrovolnické rejstříky nejsou úplné – při neúspěchu čti oddíl vsi přímo.
   Klíč písmeno/tom → ves zjistíš ze záhlaví stránek; sestav si tabulku do deníku.
3. **Mapa knihy:** z každého 5.–30. snímku jen horní pruh (název vsi, rok) v malém rozlišení, slepit pod sebe s číslem
   snímku → stavba celé knihy na jednom obrázku: `python3 -I tools/mapa_knihy.py aron|pf|ahmp <kniha> <od> <do> [krok]`
   (u archivů jen v prohlížeči z uložených snímků obrazovky: `mapa_knihy.py soubory pracovni/x_*.png`). Pak v plném
   rozlišení jen oddíl hledané vsi. Mapu oddílů zapiš do deníku.
4. **Montáž sloupců:** uvnitř oddílu vyřízni sloupec se jmény (ženich/nevěsta, dítě, ves na okraji – aspoň 35 % šířky
   strany, užší usekne jména) ze 4–8 snímků a slep vedle sebe (`mapa_knihy.py … <od> <do> 1 --vedle --ostre --vyrez
   x0,y0,x1,y1`); celý zápis čti jen u kandidátů. U vybledlých knih se
   zápisy snadno přehlédnou – tam raději celé strany.
   Snímek bývá dvoustrana: rozděl ji na půlstrany (`magick s<N>.jpg -crop 50%x100% +repage p%d.jpg`), z každé vyřízni
   sloupec a slep vedle sebe (`+append`). V knize zemřelých řazené po číslech domů tak šest stran se sloupcem „čp. + jméno“
   na jednom obrázku znamenalo 18 let jedné vsi ve třech obrázcích (mapa záhlaví `mapa_knihy.py soubory`, každý 8. snímek,
   našla oddíl vsi). **Ořez sloupce nesedí na všech stranách stejně** (stránka je na snímku posunutá): u každého výřezu
   zkontroluj, že je sloupec celý a čísla nepřetínají okraj, jinak výřez rozšiř, než napíšeš „nenalezeno“. Kniha oddaných
   má jména ženicha a nevěsty v levých ~62 % strany: `magick s<N>.jpg -crop 62%x100%+0+0 -resize 1400x`.
5. **Pasti:** sňatek bývá v oddílu vsi nevěsty, ale některé fary řadily podle ženicha (Držkov); starší knihy mají
   narozené, oddané a zemřelé proložené a bez obsahu; čísla stran v samostatném rejstříku nemusí sedět se stránkováním
   knihy. Než napíšeš „nenalezeno“, zmapuj **všechny** oddíly.
6. **Samostatné knihy vsí:** velké fary vedly pro některé vesnice vlastní knihy (Nové Strašecí × Pecínov). Hledej knihy
   i podle obce bydliště, ne jen podle fary, a u každé zkontroluj Lokality. **„Nenalezeno“ platí jen pro knihu, která ves
   pokrývá** (skutečná chyba: sňatek „nenalezen“ ve dvou farách, přitom byl ve vesnické knize správné fary).

## Když se zápis nedaří přečíst
Zůstává-li v přepisu hodně „[…]“ (zhruba každé páté slovo) nebo nečteš jména a obce, **nekonči polovičatým
přepisem** – nejdřív zjisti příčinu a zkus ji odstranit:
1. **Rozlišení.** Zjisti rozměr obrázku (`magick identify x.jpg`). Celou stranu knihy nikdy nečti z jednoho obrázku –
   před čtením se ti zmenšuje a písmo splyne. Čti po výřezech (`overit.py`, pruhy po 3–5 řádcích, nejisté místo
   `magick … -filter Lanczos -resize 300%`). Snímek okna prohlížeče (SOA Třeboň, eBadatelna, MZA) dělej až po přiblížení
   na zápis, po částech. Má-li obrázek sám málo pixelů (řádek písma pod ~25 px: náhled z portálu, fotka monitoru či
   knihy mobilem), lepší čtení z něj nevyrobíš – stáhni nebo vyfoť znovu v plném rozlišení.
2. **Kontrast** – vybledlé písmo, šedý mikrofilm nebo tmavý snímek: `--kontrast`, případně `--vylepsit` (níže, Čtení
   písma → Vybledlé písmo). Hustou ruku a hnědý inkoust na šedém papíře (gruntovní knihy 18. století) čti z pruhů
   po 3–4 řádcích v šedé s kontrastem a mírně zvětšených:
   `magick x.jpg -crop <š>x<v>+<x>+<y> +repage -colorspace Gray -contrast-stretch 2%x30% -resize 125% pruh.jpg`
   (podle upstreamu sarsonj/rodokmen-skill, gruntovní kniha Kolinec 1779 – z poloviny čitelného textu
   na dvě třetiny, slova se přestala slévat).
   Sporné slovo pak ještě jednou zvlášť na 200–300 %.
3. **Písmo a jazyk** – kurent nebo latinka, česky, německy, latinsky; nejisté písmeno porovnej se stejným písmenem
   téže ruky na stránce.
4. **Kontext** – jména a obce se čtou mnohem líp, když víš, co čekat: vsi panství, rejstřík knihy, sousední zápisy,
   u gruntovní knihy předchozí a další zápis téhož gruntu.
Když to ani pak nejde, napiš uživateli krátce: co jsi přečetl, **proč zbytek ne** (třeba „snímek okna má řádek
písma 20 px – na kurent málo“) a **co pomůže** (plné rozlišení, obec, hledané jméno). Samotné „napište mi jméno
a obec“ bez vysvětlení nestačí.

## Čtení písma
- **Rejstřík čti po sloupcích, ne celou dvoustranu naráz.** Při rychlém čtení sloupce příjmení se jméno snadno přehlédne
  (skutečná chyba: „v rejstříku oddaných 1686–1739 není“, a bylo tam třikrát – rod se pak dohledal o tři generace dál).
  Snímek v plném rozlišení rozřež na svislé pruhy a každý přečti zvlášť, řádek po řádku:
  `python3 -I tools/mapa_knihy.py aron <apu> <snímek> <snímek> --sloupce 4` (nebo `soubory <obrázek>`; hranice podle
  sloupců rejstříku, např. rodič – jméno – rok – folio: `--sloupce 0.3,0.55,0.8`; jednu stranu dvoustrany vybere
  `--vyrez 0,0,0.5,1`). **Negativní výsledek z rejstříku zapiš až po takovém čtení.**
- Ozdobná velká písmena v rejstřících 17. a 18. století řadí jména jinam, než čekáš: **Š psané jako „St“ / „Sſt“**
  (Sſtiepanek = Štěpánek), W místo V a O (Wawra, Wotawa), C/K a G/K zaměněné. Než napíšeš „pod písmenem není“, projdi
  i písmena, pod která mohl písař jméno zařadit.
- Kurentový rejstřík: totéž, plné rozlišení a pruhy (`--sloupce`). **Dopisované řádky** se snadno přečtou špatně
  (Franziska × Heinrich, strana 131 × 151) – údaj z rejstříku vždy ověř v matrice.
- **Vybledlé písmo** (mikrofilm, propiska nebo tužka 1945–1949, celé knihy hlavně v eBadatelně): je-li písmo zápisu
  světlé nebo stránka vypadá skoro prázdná, čti z výřezu s `--kontrast` (`vyrez.py … --kontrast`,
  `overit.py … --kontrast`; jinak `magick x.jpg -colorspace Gray -contrast-stretch 2%x35% x_k.jpg`). Stránku
  **neprohlašuj za prázdnou a zápis za nenalezený**, dokud ji nezkusíš s kontrastem. Do webu pak dej kontrastní výřez
  a poznamenej to v přepisu. Tmavý nebo nerovnoměrně osvětlený snímek (skvrny, stín u hřbetu), na kterém
  `--kontrast` nepomůže: `--vylepsit` (místní vyrovnání kontrastu CLAHE, posun úrovní, doostření; oba přepínače spolu
  nejdou). Nevíš-li, který pomůže, pusť `overit.py` s každým zvlášť a porovnej. Zelený tón snímku: `magick x.jpg -channel G -separate -normalize x_k.jpg`.
- Do ~1780 latina nebo čeština, pak hodně němčina (kurent), od ~1860 často čeština, ve 20. století čeština.
- Česká jména v němčině/latině: Johann/Joannes = Jan, Wenzel/Wenceslaus = Václav, Joseph = Josef, Franz/Franciscus = František,
  Maria = Marie, Anna, Katharina = Kateřina, Barbara = Barbora, Magdalena = Majdalena/Magdaléna, Theresia = Terezie,
  Ludmilla = Lidmila, Dorothea = Dorota, Apollonia = Apolena, Georg/Georgius = Jiří, Matthias = Matěj, Adalbert = Vojtěch.
- Příjmení se píše foneticky a mění se (Šaršon/Scharschon/Šaršoun, Kroupa/Kraupa). Hledej všechny varianty.
- Ženská příjmení v němčině bez „-ová“ (Maria Novak = Marie Nováková).
- Názvy obcí mívají staré tvary, třeba s předsunutým „V“ („Volešnice“ = Olešnice); při hledání obce zkus i ty.
- Kurent: dlouhé „ſ“ vypadá jako „f“, „e“ jako „n“, „h“ s kličkou dolů. Při nejistotě porovnej se stejným písmenem
  jinde na stránce stejné ruky – i u „divného“ příjmení (koncové „k“ psané skoro jako „r“: „-ek“ vypadá jako „-er“).
  Slovo rozdělené přes konec řádku („Urlau-“ / „ber“) dočti na začátku dalšího řádku.
- Daty bývají svátky (*Dominica*, *festum S. Joannis*) – v nejasných případech dopočítej.

### Slovníček (lat. / něm. → česky)
| výraz | význam |
|---|---|
| *natus / geboren*, *baptisatus / getauft* | narozen, pokřtěn |
| *copulati / getraut*, *sponsus / Bräutigam*, *sponsa / Braut* | oddáni, ženich, nevěsta |
| *mortuus, sepultus / gestorben, begraben* | zemřel, pohřben |
| *legitimus / ehelich*, *illegitimus / unehelich* | manželský, nemanželský |
| *viduus, vidua / Witwer, Witwe* | vdovec, vdova |
| *filius, filia / Sohn, Tochter* | syn, dcera |
| *patrini / Pathen*, *testes / Zeugen*, *obstetrix / Hebamme* | kmotři, svědci, porodní bába |
| *agricola, rusticus / Bauer* | sedlák, rolník |
| *Häusler*, *casarius* | domkář |
| *Inwohner / inquilinus*, *podruh* | podruh (bydlel v cizím domě) |
| *Gärtner* (na vsi) | zahradník = malý usedlík, ne nutně pěstitel |
| *Inleute*, *Taglöhner* | podruzi, nádeníci |
| *Bürger*, *civis* | měšťan |
| *Schneider / sartor*, *Schuhmacher / sutor*, *Weber / textor*, *Schmied / faber*, *Müller / molitor* | krejčí, švec, tkadlec, kovář, mlynář |
| *N.* / *No.* / *Haus Nr.* | číslo domu (popisné) |
| *ex*, *aus*, *von* | z (obce) |
| *Lungensucht*, *Abzehrung* | souchotiny (TBC) |
| *Cholera*, *Blattern* | cholera, neštovice |
| *Fraisen* | křeče (časté u kojenců) |

## Odhad roků
- Věk při úmrtí/sňatku je často zaokrouhlený o ±2–5 let. Uváděj „asi 1756“ a hledej křest v širším okně.
  I přesné datum narození v oddacím zápisu mívá špatný měsíc: když křest v něm není, projdi celý rok ±1 a farnost
  matky (dítě se často narodilo u jejích rodičů).
- Nevěsta mívala 18–28, ženich 22–32; děti po 1,5–3 letech.
- „Vdovec“ u ženicha = hledej první manželství a děti z něj.

## Index knihy místo opakovaného hledání jednoho jména
Hledání jedné osoby přeskočí všechny ostatní zápisy, a u „domácí“ knihy (kniha oddaných vsi, zemřelých farnosti) se k ní
pak vracíš pro další a další jméno a znovu čteš totéž. Proto dvě úrovně (`tools/indexy.py`, soubory `data/indexy/<klíč svazku>.tsv`):
1. **Rejstřík přepisuj po písmenech, jen podle potřeby.** Hledáš Nováka → přepiš celé písmeno N, později Svobodu → S.
   Celý rejstřík najednou jen na přání uživatele. Ušetří to cenu za písmena, která nikdy nebudeš potřebovat, a přepsané
   písmeno slouží dalším předkům stejného příjmení i dalším hledáním, takže se ke knize nevracíš. Postup:
   1. **Najdi rejstřík**, než otevřeš knihu (viz *Kde rejstřík hledat* níž). Bez rejstříku platí bod 2 nebo bod 4 v *Jak vypadá hledání v praxi*.
   2. **Zmapuj písmena** (levné, jednou na rejstřík): na kterých snímcích je které písmeno, jak ho rejstřík píše (N, Č, Ch,
      W, Sch). Zapiš `indexy.py mapa <klíč> A=3-4 B=4-6 …` – stačí písmena, která jsi viděl, a doplňuj je postupně.
      **Písmeno může pokračovat na konci rejstříku**, až za Z: pod poslední tabulkou písmene hledej poznámku „Continuatur
      littera R folio …“ nebo „Continuatio in fine“ a zapiš oba rozsahy (`K=23-32,72`), jinak písmeno označíš za přepsané
      předčasně. Má-li kniha zvlášť rejstřík narozených, oddaných a zemřelých, zapiš oddíly zvlášť: `H/N=93-94 H/Z=154-156`.
   3. **Přepiš všechny snímky písmene** (i sousední písmena na krajních snímcích zapiš, ale přepsané je jen celé písmeno):
      řádky druhu `I` se jménem, datem, stranou a značkou knihy, kam odkazuje, přes `pridej`. Pak `indexy.py prepsano <klíč> N`
      (celý rejstřík: `prepsano <klíč> vse <od>-<do>`). Zapiš i příjmení, která v něm nejsou: „N: Nováků je 5, jinde
      nejsou“ je užitečná odpověď.
   4. **Jiné tvary jména:** rejstříky psané německým pravopisem mají V i pod W (Vávra = Wawra, Otava = Wotawa), Č pod C, Cz
      nebo Tsch, Š a Ž pod Sch, I/J/Y spolu. Ženy hledej i pod rodným příjmením. `indexy.py hledej` na zmapované jiné tvary
      upozorní; přepiš je, když hlavní písmeno nic nedá. **Rejstřík řazený podle křestních jmen** (u starých knih bývá)
      po písmenech příjmení nejde: řekni to uživateli a navrhni celý rejstřík nebo průchod knihou.
   `indexy.py hledej` u svazku s mapou řekne, která písmena jsou přepsaná; „nenalezeno“ platí **jen pro přepsané písmeno**,
   u nepřepsaného ukáže, na kterých snímcích ho najdeš. I přepsaný rejstřík je jen pomůcka (rejstříky bývají neúplné a chybují).
2. **Celou knihu projdi rychlým průchodem jen tam, kam se čeká návrat:** narození (datum, ves, čp., dítě, otec, matka s rodným
   příjmením, příjmení kmotrů), sňatky (ženich, nevěsta, jejich otcové, odkud), úmrtí (jméno, věk, čp., u dětí otec).
   Jednorázovou knihu neindexuj. Kurent před ~1830 indexuje pomocník na Opusu (zadání jako u čtení kurentu v `SKILL.md`).
**Pravidla:** řádky zapisuj dávkou přes `indexy.py pridej <klíč> <soubor.json>` (JSON pole z `pracovni/`), vybledlé nebo
jistotu piš slovy (`vysoká`, `střední`, `nízká`; nejisté kusy textu s `[?]`) a ke každému řádku model a datum do `cetl` (`--cetl claude-opus-5-5/high`). Než hledáš v knize, zeptej se indexu: `indexy.py hledej <příjmení> [--ves V]`; výstup říká,
co index pokrývá (snímky, roky), takže „nenalezeno“ platí jen pro to. **Zásah z indexu není `doc`:** otevři snímek, přečti zápis
ze zvětšení (`overit.py`) a ulož ho šesti kroky. Index patří ke svazku (klíč ze `svazky.json`), ne do složky knihy v `knihy/`
(ta je v `.gitignore` a nástroj `zarad.py` ji přejmenovává); do `obsah.md` knihy dej jen řádek s odkazem na index.
Sloupce jsou stejné jako v komunitním indexu matrik (`sdileni.py`, `precteno.tsv`) a navíc `strana` a `kniha` pro rejstříky; náš index je tvůj vlastní, na web nejde a ven jde jen přes `prispevek.py` po tvém souhlasu (`sdileni.md`).

### Kde rejstřík hledat
Rejstřík bývá jinde, než čekáš. Než začneš listovat knihou, projdi v tomto pořadí:
1. **Samostatný svazek rejstříku** – v seznamu svazků fary (ARON, eBadatelna, Porta fontium) hledej „Index“, „Rejstřík“,
   „Register“; velké fary mají rejstřík přes desítky let nebo staletí (souhrnný index N/O/Z, rejstřík oddaných přes 300 let).
2. **Na konci, pak na začátku knihy** – prohlédni posledních a prvních pár snímků; u knih po vsích bývá rejstřík i
   **na konci každého oddílu vsi** nebo ručně psaný rejstřík po obcích.
3. **Roční rejstříky** – za každým ročníkem (častěji u měst): písmeno je pak roztroušené po celé knize, mapuj ho po ročnících
   (víc rozsahů odděl čárkou: `N=12,40-41,77`) a písmeno označ za přepsané, až projdeš všechny ročníky.
4. **Popis svazku** (eBadatelna „Obecný popis“, MZA „Části matriky“) rejstřík často uvádí i se snímky.
**Kam rejstřík odkazuje – ověř to dřív, než otevřeš knihu:**
- **Značka knihy** („Lit. G“, „Liber VI“, „Tom. I“) = pole „Původní název“ / „Original name“ v popisu knihy. Porovnej ji
  s `obsah.txt` všech stažených knih farnosti; kniha, kterou napovídá rozsah let, bývá jiná. „fol. X col. Y“ bývá tištěná
  strana a pořadí zápisu na ní.
- **Kniha po vsích:** čísla listů v rejstříku nemusí odpovídat stránkování (každá ves má vlastní „Pag. 1“). Vyzkoušej to na
  2–3 známých zápisech; nesedí-li, čti rovnou oddíl vsi (najde ho mapa záhlaví: `mapa_knihy.py soubory … --vyrez 0.1,0.02,0.6,0.14`).
- **Rejstřík bez let a vsí** (jen jméno a strana): ves doplň z přehledu stran vsí na začátku knihy („Consignatio locorum“).
- **Knihu se značkou z rejstříku archiv nemusí mít:** pokračuje-li po lhůtě, je dosud na matričním úřadě. Není-li v seznamu
  svazků (u východních Čech ani v pomůcce NAD 190), nedávej ji do `ke_stazeni.md`, ale piš rovnou archivní dotaz úřadu.

**Rejstřík hledaný zápis vynechá** i tehdy, když tam zbytek rodiny je (úmrtí výměnkáře chybělo, jeho vdova a děti ne).
Znáš-li dům a období, projdi před „nenalezeno“ knihu: z každé strany vyřízni jen sloupce datum, číslo domu a jméno a slož
tři strany vedle sebe (18 stran, tedy 24 let úmrtí jedné vsi, vyšlo na 6 obrázků).

Kde rejstřík je (nebo že není), zapiš do deníku a do `obsah.md` knihy, ať se nehledá znovu. Rejstřík v jiném svazku má index
pod klíčem toho svazku; sloupec `kniha` říká, kam odkazuje.

**Rejstřík přepisují pomocníci – zadání a kontrola (zkušenost z jednoho projektu: kurent 1784–1834, rejstřík zemřelých 1834–1894):**
- **Cena, řekni ji uživateli před kolem, a odhadni ji podle řádků, ne podle snímků.** Cena roste s počtem řádků na snímku: řídký rejstřík zemřelých stál asi 0,9 % pětihodinového okna na snímek dvoustrany (Sonnet/medium), hustý tabulkový rejstřík narozených (75–110 řádků na dvoustranu) asi 2,6 %, tedy třikrát víc. Na Opusu/high stál snímek asi 1,25 % u zemřelých a 1,6 % u narozených téhož rejstříku (33 snímků a 1729 řádků zemřelých ≈ 41 % okna); Opus/medium četl husté narozené za asi 1,2 % se srovnatelnou kvalitou, effort medium proto stačí. Postup: **na vzorovém snímku spočítej řádky a cenu škáluj podle nich**, neznámý oddíl pouštěj menší dávkou (odhad podle ceny zemřelých přestřelil u narozených práh 88 % okna až na 95 %). Čísla jsou z jediného projektu (plán Team), ber je jako řád, ne slib.
  **Odhady zatím vycházely spíš nízko:** vybledlý rejstřík oddaných (70–120 řádků na snímek, Sonnet) stál 2,2 % na snímek místo odhadnutých 1,3 %, tmavý rejstřík na Opusu (25 snímků, 2 400 řádků i s mapou písmen) asi 55 % okna. Proto nejdřív **jeden pomocník, změřit okno, teprve pak další**. Celý oddíl vsi v knize zemřelých (čtení jména a čp. každého zápisu) stál Sonnet asi 15 tisíc tokenů na snímek.
- **Nejlevnější postup u čitelného písma: půlka dvoustrany na jeden obrázek** (1500 px na šířku, šedá). Dva pomocníci na Opusu tak přepsali 553 řádků asi za 10 % okna a dvě kontrolované půlky byly bez chyby. Po pruzích čti, jen když to takhle nejde.
- **Hlídej oba limity a cenu si zkalibruj.** Vedle pětihodinového okna běží týdenní limit: snímek řídkého rejstříku stál asi 0,17 bodu týdne (1 bod týdne ≈ 5,5 bodu okna). Ukazatel týdne má celá procenta, takže cena jedné dávky je nejistá o ±1 bod: první dávku pusť malou (2–3 snímky), z ní spočítej cenu, a u práce „do N % týdne“ skonči s rezervou aspoň 1 bod.
  **Výchozí stropy, nedá-li uživatel jiné:** týdenní limit nepřekroč přes asi 98 %, v pětihodinovém okně neplánuj práci přes 90 %.
  Stav limitů sám nevidíš (`/usage` ukazuje čísla uživateli): nemáš-li nástroj, který ho ukáže, zeptej se na obě procenta před
  kolem a po první dávce. Nevejde-li se odhad dávky do zbytku pod stropem, dávku zmenši nebo skonči a řekni, co zbývá
  (která písmena, které snímky) – v další session se navazuje podle `indexy.py stav`.
- **Levná orientace v knize před indexem (kde začíná které písmeno, rozvrh oddílů):** pás prvního řádku každého snímku slepený pod sebe (`magick s<n>.jpg -crop <šířka>x200+0+<y> …` a `-append`, číslo snímku vypiš zvlášť) v jednom projektu stačil, v jiném nešel přečíst (pruhy horních řádků na 1100 px), stejně jako montáž zmenšených dvoustran (700 px na snímek). Písmeno oddílu z nich nezjistíš. Spolehlivě funguje náhled jednoho snímku na ~1000 px, po 3–4 snímcích pod sebou, nebo pomocník, který ze zvětšení přečte první a poslední jméno každé strany.
  U vybledlého rejstříku se osvědčil pruh horních dvou řádků dvoustrany v plné šířce a se zvýrazněním: `magick s<n>.jpg -crop 4015x380+0+200 +repage -normalize -level 10%,80% -resize 1600x …`, 8 snímků pod sebou (70 snímků = 9 obrázků); bez `-normalize -level` to přečíst nešlo. Zachyť, kde písmeno začíná i končí.
  **Písmeno z mapy je jen odhad:** kurentní „H“ a „J“ v záhlaví vypadají jako „M“ (dvě ze tří stran „M“ byly H/J/K). Do zadání piš „ověř písmeno ze zvětšeného záhlaví a podívej se i na sousední snímky ±1“.
- **Nepravidelný rejstřík (volné seznamy s vpisky, víc sloupců na stránce) nejdřív pilotem.** Rejstřík oddaných 1820–1847 psaný kurentem přečetli tři pomocníci Opus/medium na 9 snímcích se 76 % řádků s nízkou jistotou (příjmení nevěst a vsi v genitivu „z Win…“ jako `[?]`). Index byl i tak vodítkem (našel známý sňatek), ale „nenalezeno“ v něm neplatí. Než pustíš celou knihu, přečti 1–3 snímky a podle podílu nízké jistoty rozhodni: pokračovat, nebo nejdřív novější čitelnější kniha.
- **Model podle doby.** Rejstřík po ~1846 čte Sonnet jako Opus (porovnáno na 44 řádcích). U kurentu kolem 1800 dává Sonnet většině příjmení `[?]` a hledané příjmení přečetl chybně (Nowosad → „Nováček“): rejstřík před ~1830 čte Opus a **hledaná příjmení rodu po importu ověř ze zvětšení**, i když je pomocník nepřečetl s `[?]`.
  **Vybledlý rejstřík i po roce 1848** četl Sonnet chybně právě v hledaném řádku (den 14 × 17, příjmení nevěsty) a část řádků psal z paměti, když mu výřezy vypadly z kontextu: zadávej nejvýš 2 snímky na pomocníka a každý zásah ověř na snímku.
- **Otec, nebo matka podle genitivu.** Sonnet u rejstříku narozených přečetl „dcera Matěje“ jako „matka: Marie“ (1 z ~40 řádků vzorku): mužské jméno v genitivu se plete se ženským. Do zadání napiš: „otce a matku rozlišuj podle tvaru jména v genitivu (Matěje = otec Matěj, Marye = matka Marie)“.
- **Pole v zadání předepiš.** U rejstříku je `typ` vždy `I` (ne „O“ podle oddílu, to patří do značky knihy), `datum` jen `RRRR`, `RRRR-MM` nebo `RRRR-MM-DD` a nejistota data jen do `ostatni` a `jistota` (ne „1832[?]“), rok ročníku nikdy do `kniha`. Nejisté a neúplné datum `indexy.py pridej` sám zkrátí a čtené znění přesune do `ostatni`, jiný tvar a `kniha` ve tvaru samotného roku odmítne i s celou dávkou.
  **`cetl` ať pomocník nechá prázdné**, doplníš ho ty: `pridej … --cetl model/effort`. Bez nastaveného effortu piš `default` (`claude-opus-5-5/default`); jiný tvar nástroj odmítne.
- **Značka knihy v jednotném tvaru.** Sloupec „littera matricae“ (značka knihy u řádků po ~1820) patří vždy do `kniha`, ve tvaru `Z lit. L.P` (typ knihy, `lit.`, značka); ne „Lit. P“ ani „Z L–P“ a ne do `ostatni`. Zadání pomocníkovi tvar předepiš, tři pomocníci ho jinak zapsali třemi způsoby. Značky knih bývají různé (rozsah let, písmeno, číslo svazku): pro jednu knihu drž jediný zápis, co v rejstříku stojí, opiš doslova a nic nedomýšlej. Značka nese písmeno oddílu i u rejstříku oddaných („O Tom. I“), jinak se splete se značkou zemřelých. Sloupec „Litt. matricae vet. | nova“ má dvě písmena: opiš obě doslova a čtení „J = I“ z kurentu nepřenášej na druhé písmeno, kde J a F/H rozlišují různé knihy; sjednocuje se až při importu. `indexy.py pridej` po zápisu vypíše všechny různé značky v souboru – jsou-li dvě totéž psané jinak, sjednoť je (viz `indexy.py --help`).
- **Posunuté sloupce: páruj podle pořadí, ale jen když sedí počty.** Písař psal místo, datum a list o půl řádku až celý řádek výš nebo níž než jméno a několik jmen spojoval složenou závorkou. Přiřazení „k nejbližšímu řádku“ dalo chybné místo celé řadě jmen. Spolehlivý postup do zadání:
  1. vypiš zvlášť jména a zvlášť řádky dat (místo, datum, list) shora dolů a **spočítej je; počty musí na půlce strany sedět** (závorka = jedno místo pro víc jmen),
  2. spoj je podle pořadí a ověř na kotvě: jeden známý zápis a značka N/O/Z, která stojí ve výšce jména,
  3. typ zápisu zkontroluj podle čísla listu (v knize pro N, O i Z mají oddíly oddělené rozsahy listů) – chytí posunutý řádek,
  4. nesedí-li počty nebo kotva, nic nedomýšlej (ani podle obvyklých listů vsi): `[?]` a `jistota` nízká.
  Výřez zvol tak, aby jméno, značka i datum téhož zápisu byly vidět naráz: 6 pásů na stranu (17 % výšky, 1400 px) fungovalo lépe než čtvrtiny strany i než pruhy po 5 řádcích. U širokých stran pomohl sloupec jmen slepený se sloupcem místa a listu, zvětšený 2×. Čtení hlavním modelem stálo asi 2 % okna na stranu (45 řádků).
- **Stejnojmenní lidé na jednom snímku** (rejstřík bez dat) se od sebe liší vsí a listem, proto ves patří do `obec` a list do `strana` – `indexy.py pridej` podle nich řádky rozlišuje; do `osoby` ves nepřipisuj. Dva úplně stejné řádky na téže straně (dvě děti „Malík Josef – 42“) nech v jedné dávce oba, zapíšou se oba; překryv snímků mezi pomocníky proto před `pridej` odstraň.

## Stavy údajů v datech
| stav | kdy |
|---|---|
| `doc` | přečteno přímo na snímku zápisu, který osobu jednoznačně identifikuje |
| `prob` | silná shoda (jméno, doba, místo, dům, řemeslo), ale bez přímého zápisu; vždy `note` proč |
| `fam` | od rodiny / z rodinného dokumentu |
| `mh` | jen z cizího stromu na internetu |
| `unk` | známe jen místo v rodokmenu |

## Typické pasti (ze skutečného výzkumu)
- Písař spletl jméno dědečka (Josef místo Václava) – rozhodne více zápisů téže rodiny.
- Dítě zapsané pod jiným křestním jménem, než jakým ho volala rodina (Františka → v rodině Anna).
- Předek v dospělosti „Jan“ byl pokřtěn jako Václav: starší Václav zemřel a mladší dítě dostalo jeho jméno, v dospělosti
  ho volali jinak. V rejstříku proto hledej **všechny děti rodičů** (podle příjmení a domu), ne jen hledané jméno.
- Rejstřík ukazuje „špatné“ křestní jméno ve správné rodině nebo domě? Otevři zápis – písař mohl jméno v matrice
  opravit (přeškrtnuté Jan → František) a do rejstříku se opsalo to původní.
- Sňatek pár měsíců před porodem nebo po něm – není chyba, jen „svatba na poslední chvíli“; zajímavost pro web.
- Nemanželské dítě nese příjmení matky; otec chybí nebo je dopsán později (legitimace na okraji).
- Stejný předek dvakrát v rodokmenu (vzdálení příbuzní se vzali) – v datech `SAME`.
- **Sňatek sourozenců:** rejstřík oddaných podle ženicha najde sňatek sourozenců jen po mužské linii; sestřin sňatek hledej
  pod příjmením ženicha (okraj jejího křtu „odd. za …“ ho prozradí). Do knihy oddaných se trefíš na 1.–2. pokus, když
  z dvou zápisů s datem odhadneš kalibraci „snímek na rok“ (typicky 2–2,5 snímku na rok).
- **Nemanželské dítě:** poznámka „ill“ na okraji rejstříku a sloupec „Lože“ v knize narozených jsou silná stopa, že
  příjmení dítěte je matčino rodné. Rodinné „prababička byla Němcová“ pak bývá jméno po manželovi. Past při hledání otce.
- **Lhůta 75 let neznamená online:** svazek může být v ARON vypsaný a mít `scans: 0` (`aron_search.py … --sken`).
- **Čtení uživatelem:** po prvním čtení ukaž uživateli výřez a nejistá místa (datum, jména, příjmení kněze) vyjmenuj. Jednou
  opravil čtyři místa u zápisu z roku 1908 a u kurentu 1861 se shodl; uživatel čte kurent často lépe než model, jeho čtení
  z jiného zvětšení ověř na výřezu, nezamítej ho. Jméno kněze ověř podle podpisu u sousedních zápisů téhož snímku (webem
  se zjistit nedá). U místa čteného z kurentu se zeptej uživatele hned, nehádej („Čikví“ = Jíkev). Když čteš svědka nebo
  datum, stáhni celou stránku snímku (ne jen výřez): opakující se svědci pomohou dočíst jméno. Výřezy pro ověření
  pojmenuj verzí (`kmotri_v1.jpg`, `kmotri_v2.jpg`) a u každého napiš, co obsahuje; nepřepisuj soubor stejným názvem,
  uživatel by četl starý obsah.
- **Strojové čtení kurentu nepomáhá (zkoušeno 2026-11):** lokální HTR Kraken (modely Weil `german_handwriting`, Kurrent v3,
  Baránkův `rec_bohemica`) trefil na českém kurentu 1799–1919 z mikrofilmu jen 2–8 % jmen, a cizí AI modely zadaného
  výřezu si příjmení, vazby a záhlaví vymýšlely a psaly u nich „jisté“ (dvojitý kříž † vyložily jako značku negramotných).
  Pro první polovinu 19. století je nenabízej ani jako čtení, ani jako druhý pár očí. Čtení z kurentu zůstává na modelu
  s ověřením uživatelem.
- Německé „ss“ v kurentu (dlouhé s + s) vypadá jako znak s tahem dolů a čte se snadno jako p/n: „Strassnov“ = Strašnov.
- Zápis o dvoustraně (`overit.py` s celou šířkou dá levou a pravou polovinu): rámeček čtený zápis přes celou dvoustranu.
  ImageMagick `-crop 50%x100%+50%+0` bere offset `+50%` jako 50 pixelů; pro pravou polovinu použij pixely (`W/2`).
  U sporné číslice (80 × 86, 1885 × 1888) stáhni celý snímek a vyřízni jen řádek: výřezy 825 px na číslice nestačí.
- **Měsíc u zápisu bez měsíce** neber z předchozího řádku naslepo: pod „31. 5. / 1. 6.“ stál zápis jen s „15.“ a pod ním
  „12./13. 5.“ (kniha narozených 1820) – stránka nešla po dnech. Podívej se na data nad zápisem i pod ním, na obou stranách.
- **Opis zápisu v druhé knize přečti taky.** Tentýž sňatek bývá ve dvou knihách jedné fary a opis je někdy čitelnější (1794:
  opravil jméno otce nevěsty a doplnil povolání a bydliště). Vede-li rejstřík do jiné knihy, než kterou už máš, porovnej je.
- Index nenašel ≠ zápis neexistuje. Zapiš, co přesně jsi prošel.
- **Rejstřík odkazuje „list N“ a farnost má víc knih téhož typu:** list nemusí mířit do knihy, kterou čekáš. Rejstřík 1784–1833 odkazoval zemřelé na listy, které v knize 1815–1856 patřily jiné vsi z let 1846–1848; správná byla starší kniha 1784–1815. Kniha může mít i dvojí (přepsané) stránkování. Než list otevřeš, ověř podle záhlaví (ves, rok), že je to kniha, kam rejstřík míří.
- Oddací zápis uvádí „narozen dle mat. IV f. 149“ – podle folia najdeš křest jedním stažením (folio ≈ snímek − posun knihy).
- Pomocníci (subagenti) a OCR/AI čtou historické písmo chybně – vždy ověř sám.

## Technické pasti (macOS, zsh) – napiš je i pomocníkům do zadání
- Síť: jen přes brzdu `tools/slusne.py`; po hlášce „zastavený“ (kód 3) skončit, nic neopakovat ani neobcházet a říct to
  (SKILL.md, „Šetrně k archivům“; pravidla opsat do zadání).
- Shell je zsh: `for a in "x y z"; do set -- $a` slova nerozdělí (v zsh `${=a}`); `ls F*` bez shody = chyba
  „no matches found“; `echo ====` je chyba (`=` na začátku slova). Složitější smyčky pouštěj přes `bash -c '…'`.
- ImageMagick: seznam souborů předávej jako jednotlivé argumenty, ne jednou proměnnou s mezerami.
  `-annotate` potřebuje písmo: `-font /System/Library/Fonts/Supplemental/Arial.ttf` (bez něj spadne na „unable to read
  font“; totéž `montage -label`, s týmž `-font` projde – ověřeno ImageMagick 7.1.2) – pořadí výřezů raději vypiš zvlášť.
- Ověření čtení: `python3 -I tools/overit.py <snímek> x0,y0,x1,y1 pracovni/over [v]` (zlomky 0–1, ne pixely) – zápis rozdělený na dvě poloviny
  vměstnané do 1900 × 1900 px a překryté o 8 % oblasti (dvoustrana je jinak nečitelná).
- Výřez pro web (`vyrez.py`) dělej jen na **čtený zápis** (případně s hlavičkou sloupců), ne na celou dvoustranu –
  na webu by byl nečitelně malý. Celá stránka je v `zdroje/` a na portálu přes odkaz.

- Souřadnice: `vyrez.py` a `overit.py` berou zlomky **celé stránky**, `ramecek.py` zlomky **výřezu** – máš-li místo na celé
  stránce, dej `ramecek.py <klíč> --stranka …` (oblast výřezu si zapamatoval `vyrez.py`, u staršího výřezu `--vyrez`); při
  ověřování z výřezu proto `zvyrazneni.json` (zlomky výřezu) nepřenášej 1:1 do `overit.py`: projdi zmenšený celý snímek
  (`magick … -resize 1800x`) a zlomky odečti z něj. `vyrez.py … x` na zkoušku vytvoří `x.jpg`, ručně ho smaž. Při ořezu
  zápisu zkontroluj, že výřez zahrnuje i okrajovou poznámku pod posledním řádkem.
- Úzká čtení: celý pás stránky (1500×700) je pro model málo čitelný; půlka pásu zvětšená na 160 % s doostřením
  (`magick … -crop 55%x100% -resize 160% -sharpen 0x1`) dá čitelné i sloupce matek a kmotrů. Rychlé procházení knihy
  zemřelých: dvě sousedící stránky `magick s78.jpg s79.jpg -resize 1300x -append m.jpg` stačí na jména a čísla domů; zápis
  pak čti v plném rozlišení (`overit.py`).
- **Levné čtení snímku z `knihy/*_manual/`:** náhled celého snímku 800 px v šedé → půlka strany 1100 px → výřez jednoho zápisu
  → zvětšení jednoho slova. Sňatek se tak našel a přečetl asi za 2 % pětihodinového okna.
- Vybledlé zápisy a kurent 19. století: pomohlo zvětšení 3–4,5× s `magick … -normalize -gamma 0.55 -unsharp 0x1`;
  `-level 20%,85%` a prosté zvětšení 1,5–1,9× slabý inkoust spíš smazaly. Pomohlo i srovnání písmen se stejnými slovy
  téhož písaře na jiných řádcích téže strany. Čtení slabších míst nech silnějšímu modelu jednotlivě, hlavní session ověří.
- zsh: `set -- $var` a `F="a b"; git add $F` proměnnou na slova nerozdělí (v bash ano); cesty při `git add`/`commit` piš
  přímo. `git commit -o -m "…" -- cesty`: `-m` musí stát před `--`. `cd` v jednom příkazu Bash se přenese do dalších
  (změní pracovní adresář celé session): piš absolutní cesty nebo `( cd … && … )`. `pgrep` v sandboxu Claude Code nefunguje,
  běh skriptu se pozná jen podle jeho logu. Dlouhý běh pusť jako skript s vlastním logem po snímku přímo jako
  background příkaz (`nohup caffeinate … &` uvnitř skončí hned s „started“ a nic neohlásí); po notifikaci vždy
  zkontroluj log. Dva příkazy v jednom bloku nástrojů běží souběžně: závislé kroky dej do jednoho příkazu.
- Sandbox Claude Code: `sips` selže („Cannot write to file /var/folders/…“), obrázky upravuj přes `magick` nebo Pillow.
- Sandbox Claude Code: `git init`, `git add`, `commit`, `checkout` a `merge` potřebují zápis do `.git` a `.claude/settings.json`,
  proto je pusť mimo sandbox se souhlasem uživatele. `uv venv` a `uv pip install` selžou na zápisu do `~/.cache/uv`;
  pomůže `UV_CACHE_DIR=<projekt>/pracovni/.uv_cache` (složka je v `.gitignore`) a povolená síť pro `pypi.org`.

## Technické pasti (Windows) – napiš je i pomocníkům do zadání
(Nahrazují první dva body macOS sekce; body o `overit.py` a výřezu platí i tady.)
- Python: `python -I -X utf8 tools/<nástroj>.py` (ne `python3` – bývá to nefunkční alias z Microsoft Store). Bez `-X utf8`
  je výstup do roury v cp1250: čeština se rozbije a skripty spadnou na „≈“ a „→“ (nástroje skillu si výstup přepnou
  do UTF-8 samy, vlastní jednorázové skripty ne – `-X utf8` proto používej vždy). Totéž platí při
  přesměrování do souboru (soubor z `… --osoby > x.py` by jinak vznikl v cp1250; ve Windows PowerShellu 5.1 `>` dokonce
  zapisuje UTF-16 – přesměrovávej v Git Bash). Proměnná `PYTHONUTF8` s `-I` nefunguje.
- ImageMagick je `magick`, nikdy `convert` (`convert` je ve Windows systémový nástroj na převod disku z FAT na NTFS).
  Po instalaci přes winget je `magick` v PATH až po restartu Claude Code. Písmo pro `-annotate`: `-font C:/Windows/Fonts/arial.ttf`.
- Limit délky příkazové řádky je 32 767 znaků – stovky souborů (dlaždic) v jednom příkazu `magick` neprojdou
  (WinError 206); skládej po řádcích.
- Skripty `.sh` přes Git Bash (`bash tools/…`). Markdown a JSON nikdy neupravuj `sed -i` (escapy v Git Bash rozbijí
  soubor) – data zapisuj podle pravidla „Zápis do dat“ v SKILL.md.
- Windows nerozlišuje velikost písmen v názvech (`o_29.jpg` = `O_29.jpg`) – náhled a plné rozlišení odliš předponou
  (`nahled_`, `plne_`), jinak se přepíšou.
- Datové soubory zapisuj v UTF-8 **bez BOM** (Windows PowerShell 5.1 s `-Encoding UTF8` přidá BOM a `osoby.py` pak nejde načíst).

