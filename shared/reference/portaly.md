# Portály archivů a jak z nich dostat snímky

> Sekce Street View, NCAP a Fortepan: převzato z vzoha/dejiny-domu-skill (skills/dejiny-domu/reference/portaly.md), commit 32bef07, beze změn. Sekce Encyklopedie dějin měst, Místní fotoarchivy, Slavné vily, Heimatbücher, Bundesarchiv a Bildarchiv Austria/Polona/SBC: ze stejného souboru, commit 5c1715b, beze změn textu (odkazují i na nástroje, které tu zatím nejsou, např. `akon.py`; postupuj ručně). Ostatní domovní portály (veduty, Ostrava, Europeana…) tu zatím nejsou, jejich přehled drží `prameny.md`. Sekce DNNT: ze stejného souboru, commit eb7e19c; podmínky NDK a seznam knihoven ověřeny znovu 14. 12. 2026, tvrzení o registraci v jednotlivých knihovnách vynechána, přidán příklad hledání předka.

Matriky jsou online u osmi státních archivů – podle toho, **kde předci žili** (dnešní kraje zhruba odpovídají):

| Archiv | Oblast | Portál s matrikami | Vyzkoušeno se skillem |
|---|---|---|---|
| SOA Zámrsk | východní Čechy (Hradecký a Pardubický kraj) | ARON – aron.vychodoceskearchivy.cz | **ano – hotové nástroje** |
| SOA Praha | střední Čechy | eBadatelna – ebadatelna.soapraha.cz | **jen v prohlížeči** – archiv nástroj od 2. 11. 2026 zakazuje (postup níže; i urbáře a gruntovní knihy) |
| SOA Plzeň | západní Čechy | Porta fontium – portafontium.eu | **ano – nástroj `portafontium.py`** |
| SOA Třeboň | jižní Čechy | digi.ceskearchivy.cz | **jen v prohlížeči** – archiv nástroj od 2. 11. 2026 odmítá (postup níže) |
| SOA Litoměřice | severní Čechy | Digitální badatelna – digi.soalitomerice.cz | **částečně – `soal_zoomify.py`** (knihu najdi v prohlížeči) |
| AHMP | hl. m. Praha | Archivní katalog digi.ahmp.cz/pragapublica (starý katalog.ahmp.cz skončil 30. 11. 2026) | **jen v prohlížeči, Claude in Chrome** (postup jako ZA Opava); `ahmp_search.sh` a `ahmp_scan.py` už nefungují |
| MZA Brno | jižní Morava, Vysočina z části | Acta Publica – www.mza.cz/actapublica | **jen v prohlížeči** – snímek obrazovky přiblíženého zápisu (postup níže) |
| ZA Opava | severní Morava a Slezsko, Olomoucko a Litovelsko | Digitální badatelna – digi.archives.cz/da/ | **jen v prohlížeči, Claude in Chrome** – snímek obrazovky přiblíženého zápisu, celý snímek z mezipaměti prohlížeče (postup níže; CAPTCHU řeší uživatel) |
| Národní archiv | židovské matriky (HBMa), soupisy; pražské policejní přihlášky 1850–1914 | HBMa: VadeMeCum NA – vademecum.nacr.cz (Digitální badatelna → Matriky židovských náboženských obcí; stará adresa badatelna.eu už nepatří archivu); digi.nacr.cz/prihlasky2 | přihlášky **ano – `policie_prihlasky.py`** |

Sčítání lidu (sčítací operáty 1857–1921) po archivech: `scitani.md`.
Adresy u nevyzkoušených portálů ověř při prvním použití (portály se mění). Pro pohraničí a mimo ČR viz `metodika.md`
(kapitola Prameny mimo ČR; Matricula pro Rakousko/Německo, Geneteka pro Polsko, FamilySearch pro Slovensko) a níže.

**Claude in Chrome – výstup JavaScriptu** (platí pro všechny portály):
- Výstup, který obsahuje adresu s parametry (`?`, `&`, `=`) nebo dlouhý hex, rozšíření zahodí jako
  „[BLOCKED: Cookie/query string data]“. Vracej jen cestu (`location.pathname`, `new URL(a.href).pathname`) a hodnoty
  parametrů zvlášť, případně znaky `?&=` nahraď mezerami; celou adresu slož až v shellu.
- Výstup se ořízne asi na 1000 znaků (u seznamů asi 30 řádků) – delší seznamy vypisuj po částech (`.slice(0, 25)`, …).
- Snímky obrazovky na těžkých stránkách padají na timeout; text čti přes `get_page_text` / `read_page` nebo
  `innerText`.

## ARON (SOA Zámrsk) – hotové nástroje
- **Hledání svazků:** `python3 -I tools/aron_search.py "Holice"` → řádky `apu_id | signatura, roky | druh, obce`.
  Popis obsahuje druh knihy (NAROZENÝCH / ODDANÝCH / ZEMŘELÝCH, index) a všechny obce farnosti.
- **Informace o svazku:** `python3 -I tools/aron_img.py <apu_id> info` → název a počet snímků.
- **Stažení snímku:** `python3 -I tools/aron_img.py <apu_id> <snímek> 1 pracovni/holice_n_57.jpg`
  (úroveň 1 = poloviční rozlišení – stačí na orientaci; 0 = plné rozlišení – na čtení a výřez).
  Jen část stránky v plném rozlišení: `… <snímek> 0 pracovni/detail.jpg 0.0,0.4,1.0,0.7`.
  Nástroj stáhne celý sken jedním požadavkem (jako tlačítko „stáhnout“ v ARONu) a zmenšení i výřez dělá z disku;
  další výřezy téže stránky už na archiv nejdou. Dlaždice (desítky pomalých požadavků) jen jako záloha.
- **Je svazek online?** `aron_search.py` vypíše i svazky bez skenů; `aron_search.py "Obec" "" 40 --sken` doplní u každého
  (nejvýš 40) počet snímků nebo „BEZ SNÍMKŮ“. Lhůta 75 let ještě neznamená online: digitalizace pokulhává (oddací kniha
  a rejstřík oddaných z roku 1939 skeny neměly, kniha narozených téže farnosti ano).
- **Víc snímků najednou:** `python3 -I tools/aron_img.py <apu_id> rozsah 546-578 [úroveň] [složka]` stahuje po jednom
  (výchozí složka `pracovni/aron_<apu8>/`, soubory `s<n>.jpg`), hotové přeskočí, vypíše OK/SELHALO u každého snímku
  a po třech selháních za sebou skončí s výpisem, co chybí. Rychlost serveru kolísá (5 s i 7 min na snímek): nejdřív
  zkus jeden snímek. `info` může odpovídat z mezipaměti (`pracovni/.cache_aron`), takže není test dostupnosti serveru.
- **Kontrola farnosti:** obec nemusí patřit do knihy sousedního města ve stejné farnosti či děkanství. `aron_search.py "Obec"`
  vypisuje i rejstříky společné pro celou skupinu farností (řádky „farnost (A, B, C…)“), což svádí k dojmu, že obec je
  ve farnosti města. Než začneš číst velkou knihu, ověř, že obec nemá vlastní svazek („matrika NAROZENÝCH, Obec“ s menším
  počtem snímků): jednou se pět hodin stahovala kniha sousední farnosti (578 snímků), přitom vlastní kniha obce měla 102.
  U stejnojmenných obcí hlídej kraj.
- **Odkaz na snímek** (pole `odkaz` v `zaznamy.json`): `python3 -I tools/aron_img.py <apu_id> link <snímek>`.
  Odkazy z verzí do 0.9.9 otevíraly první snímek knihy; `aron_img.py opravit-odkazy` vypíše, které opraví, a
  `--zapsat` je opraví (jen pole `odkaz`, jeden dotaz na ARON za svazek, který není v mezipaměti).
- **Svazek do dat:** `python3 -I tools/aron_img.py <apu_id> svazek` (klíč = prvních 8 znaků apu_id → pole `svazek` v zápisu).
- V ARON jsou i další fondy (některé gruntovní knihy, kroniky, sčítací operáty okresních archivů – `scitani.md`) –
  `aron_search.py "Obec" "název fondu"`.
- Stejnojmenných obcí bývá víc (Vinice u Hořic × Vinice u Velké Jesenice). Výsledky jsou seřazené podle farnosti;
  zúžit jde víc slovy oddělenými čárkou, která musí být v popisu všechna: `aron_search.py "Vinice,Hořice"`
  (nebo hledej sousední obec či farní obec).
- U starých far hledej nejdřív **souhrnné indexy** (popis „index NAROZENÝCH…“ přes mnoho let), často sahají do 17. století.
- Obec nenalezena? Zkus název **bez přívlastku** („Lhota“ místo „Horní Lhota“) a starý název. Starší matriky
  (před ~1784) bývají ve faře sousedního města; indexy fary mají oddíly po vesnicích
  („Copulati Gross Lhota“).
- Ber ohled na server: stahuj jen to, co čteš; žádné hromadné stahování celých svazků.

## SOA Třeboň (digi.ceskearchivy.cz) – jen v prohlížeči
- **Od 2. 11. 2026 archiv nástroj odmítá** (HTTP 403 podle User-Agentu „rodokmen“), `trebon.py` je odstraněn a brzda
  skripty na digi.ceskearchivy.cz zastaví. Neobcházej to (jiný User-Agent, vlastní skript). Matriky čti v prohlížeči
  (nejlépe Playwright) stejně jako u MZA: přiblížit zápis, uložit snímek obrazovky, `vyrez.py`. Tempo aspoň 10 s mezi
  stránkami, výslovným krokem čekání (SKILL.md, Šetrně k archivům), jen stránky, které čteš, žádní pomocníci; záložku
  NÁHLEDY (asi 15 miniatur naráz) otevírej jen výjimečně. Bez prohlížeče ať pošle snímky
  obrazovky uživatel.
- **Podmínky archivu (listopad 2026):** při otevření knihy vyskočí „Podmínky použití“ (totéž v Nápovědě, kap. 2,
  `https://digi.ceskearchivy.cz/help/2`), které upřesňují podmínky využití AI. Správce skillu je vykládá tak, že
  omezují **stahování snímků** (skripty, dlaždice, `fetch`, export za uživatele), ne čtení v prohlížeči a snímek
  obrazovky přiblíženého zápisu tempem člověka. Je to výklad, ne svolení archivu: řekni ho uživateli a nech rozhodnout
  jeho. Okno s podmínkami („Rozumím a přijímám“) odklikne uživatel sám, ne ty. Když nesouhlasí, použij jinou cestu
  (FamilySearch níže, nebo snímky přečte či vestavěným exportem pro registrované pošle uživatel); nikdy neskonči bez ní.
- **Ověření člověka (ALTCHA):** od 10. 11. 2026 může portál před snímkem ukázat „Ochrana webu aktivována… ověřte, že
  jste člověk“. Ověření projde jen uživatel sám ve svém prohlížeči – ty ho neřeš ani neobcházej, zastav se a řekni mu to.
  Okno o skončené relaci stačí potvrdit.
- **Jiná cesta: FamilySearch.** Katalog má knihy SOA Třeboň po farách („Czech Republic, <okres>, <fara>, church records“,
  autor „State Regional Archive. Třeboň“), snímky po přihlášení. Svazky s posledním zápisem po ~1925 jsou zamčené
  a dobrovolnické rejstříky DigiArchivu tam nejsou.
- Fara malé obce: stránka obce v DigiArchivu ji uvádí v „Historické údaje“ (farní úřad).
- Obec: `https://digi.ceskearchivy.cz/<Obec>` (bez diakritiky a mezer, např. `RatiborskeHory`) → stránka místa, vlevo
  „Matriční knihy“ (stránka je v rámci `ram_obsah`) → seznam knih s roky a obcemi; kliknutí otevře knihu v nové záložce.
  **Zkontroluj název a okres**: u stejnojmenných obcí portál vybere jinou (Buk → Bukovka), u měst i okres nebo synagogu.
  Malé osady portál nezná (Malá Chyška) – hledej farní nebo sousední obec a osadu v popisu knih.
  Na stránce místa jsou vlevo kromě matrik i **pozemkové knihy** a **kroniky** (v anglické verzi LAND REGISTERS,
  CHRONICLES) a sčítání lidu (níže).
- Snímek: `https://digi.ceskearchivy.cz/<kniha>/<snímek>` (zároveň trvalý odkaz). Knihy mívají dobrovolnický jmenný
  rejstřík (stránka místa → „Rejstříky“) – obrovská úspora; ne každá kniha ho má.
  Adresa `…/<kniha>/<snímek>/<x>/<y>/100/0` otevře snímek rovnou ve **100 %** se středem v bodě x, y (pixely plného
  rozlišení) – na čtení a snímek obrazovky jednoho zápisu často stačí bez přibližování úryvkem níže.
- **Každé zobrazení snímku stáhne všechny dlaždice znovu** – i šipka zpět na snímek, který byl právě na obrazovce
  (rám se načte znovu s novým tokenem, mezipaměť prohlížeče nepomůže). Na snímku proto vyřiď všechno najednou: přibliž
  a přečti všechny zápisy, které můžeš potřebovat, než přejdeš dál.
- Prohlížeč je Zoomify v rámci `ram_obsah`. Postup: snímek okna (scale css) → odečti rohy zápisu → úryvek níže
  (browser_evaluate) schová panely Navigátor a Náhledy, přiblíží zápis a vrátí odkaz `/<kniha>/<snímek>/<x>/<y>/<zoom>/0`
  přímo na zápis (do `odkaz`) → snímek okna v rozlišení zařízení do `pracovni/trebon_<kniha>_<snímek>.png` → `vyrez.py`
  (ořízni lištu nahoře a dole):
  ```js
  async () => {
    const [x0, y0, x1, y1] = [185, 688, 590, 795];   // rohy zápisu na snímku okna (CSS px)
    const f = document.querySelector('iframe[name=ram_obsah]'), d = f.contentDocument, vp = f.contentWindow.Z.Viewport;
    if (!d.getElementById('rodokmen-skryj')) d.head.insertAdjacentHTML('beforeend',
      '<style id="rodokmen-skryj">#navigat_b,#thumbs_b{display:none!important}</style>');
    const r = f.getBoundingClientRect(), z = vp.getZoom(), c = vp.calculateCurrentCenterCoordinates();
    const W = vp.getViewW(), H = vp.getViewH();
    const obr = (x, y) => ({x: (x - r.left - W / 2) / z + c.x, y: (y - r.top - H / 2) / z + c.y});
    const a = obr(x0, y0), b = obr(x1, y1);
    vp.zoomAndPanToView((a.x + b.x) / 2, (a.y + b.y) / 2, Math.min(W / (b.x - a.x), H / (b.y - a.y)));
    await new Promise(ok => setTimeout(ok, 6000));
    return location.href;
  }
  ```
  Souřadnice ber vždy z aktuálního snímku okna (po načtení stránky nebo `vp.reset()`), ne ze staršího. V Claude in
  Chrome má snímek obrazovky jiné měřítko než CSS px – souřadnice z něj vynásob `innerWidth / šířka snímku`.
- Svazek do `svazky.json` přes `zapis.py` (Ostatní portály, krok 4, klíč `trebon_<kniha>`).
- Některé fary mají knihy po vesnicích, které nejsou v seznamu knih místa (Vacov → Žár) – hledej podle titulků knih fary.
- **Sčítání lidu 1857–1921** se jmennými rejstříky napříč archivem (HLEDÁNÍ → Jmenné rejstříky → Typ materiálu:
  Sčítání lidu): postup v `scitani.md`.
- **Civilní matriky (1920–1945) lidí bez vyznání** jsou v knihách okresních úřadů (např. Tábor, kniha 12304) a mají
  dobrovolnický rejstřík. Dobrá cesta, když farní matrika mlčí. U obce se neukážou (patří okresu) – hledej u okresního města.

## SOA Plzeň (Porta fontium, portafontium.eu) – `tools/portafontium.py`, bez prohlížeče
- **Obec → knihy:** `portafontium.py obec "<obec>"` → všechny knihy s obcí v popisu, seskupené podle fary a seřazené podle
  let (kniha | obce | roky a druhy: `*` N, `oo` O, `+` Z, `i` index | popis). Je z něj vidět i přechod obce mezi farami
  (Bučí: Dolní Bělá do 1795, Krašovice od 1787) a civilní matriky okresních úřadů. Portál hledá i historické a podobné
  názvy – stejnojmenné obce jiných far (Bučí × Buč u Komárova) vyřaď podle sloupce obcí. Nic nenalezeno? Zkus jiný tvar
  (Stajanovice × Stojanovice, německý název) nebo sousední obec.
- `portafontium.py fara <fara>` → všechny knihy fary ve stejném tvaru. `<fara>` je název („Dolní Bělá“, „Mýto“ –
  diakritiku nástroj odstraní) nebo část adresy fary (`dolni-bela`); stejnojmenné fary mají příponu okresu
  (`plana-ps`, `radnice-ro`) – správnou adresu ukáže `obec`.
- `portafontium.py info <kniha>` (`dolni-bela-17`) → signatura, druh, text desky a **obsah** – u knih psaných po vesnicích
  vypíše, na kterých foliích je která obec („Ves X z let 1862–1901 = fol. 121–200“).
- `portafontium.py snimek <kniha> <snímek> pracovni/x.jpg [nahled] [x0,y0,x1,y1]` → celá stránka v plném rozlišení jedním
  požadavkem (IIIF), `nahled` = 1/4. Číslo snímku = pořadí náhledu v prohlížeči; soubory nesou číslo folia
  (`dolni-bela-17_0951` = fol. 95), takže u knih se souvislou foliací je **snímek ≈ folio**.
  Odkaz z cizího rodokmenu (MyHeritage) s `…_0450` v adrese je proto folio 45, ne snímek – stáhni i sousední snímek.
- `link <kniha> <snímek>` → trvalý odkaz, `svazek <kniha>` → `svazky.json` (klíč `pf_<kniha>`).
- **Tempo:** portál žádá 10 s mezi dotazy (robots.txt „Crawl-delay: 10“) – brzda to drží sama, i u snímků.
- Bez prohlížečového User-Agentu portál vrací 403 (nástroj ho posílá). Jmenné hledání portál nemá – indexy jsou jen uvnitř knih
  (`*i`, `ooi`, `+i` v seznamu knih fary). Stránky portálu proto nestahuj přes `slusne.py curl` – dostane 403 a brzda
  zastaví celý portál na 30 minut; používej `portafontium.py`.
- Knihy bez popisu („Plný popis bude zveřejněn…“, typicky 20. století): `info` neřekne, zda je kniha po obcích, nebo
  chronologická – stáhni `nahled` prvních dvou a pár dalších snímků. U oddacích knih 20. století náhled stačí na jména
  snoubenců; plné rozlišení jen u nalezeného zápisu.
- Portál má i **kroniky** (u části okresů jen ukázka prvních snímků) – ty jen v prohlížeči, `portafontium.py` umí
  matriky, úřední knihy a sčítání.
- **Gruntovní knihy a urbáře** (záložka Úřední knihy, adresa `…/amtsbuch/<archiv>/<fond>/<kniha>`, i okresní archivy kraje –
  Klatovy, Domažlice, Tachov…): `info`, `snimek`, `link` a `svazek` berou i takovou knihu – celou adresu nebo
  `soap-kt/am-kolinec/k05` (klíč `pf_soap-kt_am-kolinec_k05`). Knihu najdi v prohlížeči: Vyhledávání → Úřední knihy
  (Místo = obec, Typ knihy = pozemková kniha). Nečti ji ze snímku okna prohlížeče – stáhni snímek nástrojem
  a čti po pruzích (`matriky.md` → Když se zápis nedaří přečíst).
- **Sčítání lidu 1857–1921** (SOkA západních Čech): `portafontium.py scitani "<obec>" "<soudní okres>"`, `domy <id>` –
  postup v `scitani.md`.

## SOA Praha (eBadatelna, ebadatelna.soapraha.cz) – jen v prohlížeči
- **Od listopadu 2026 archiv omezuje i automatizovaný provoz** (oznámení na úvodní stránce: „automatizované bezpečnostní
  opatření a limity“). Čtení v prohlížeči tempem člověka dál funguje (ověřeno 13. 11. 2026 v Playwrightu). Narazíš-li
  na stránku s omezením, „Forbidden“ nebo snímek, který se nenačte, skonči: `python3 -I tools/slusne.py zastav
  ebadatelna.soapraha.cz "omezení v prohlížeči"` a čtení předej uživateli.
- **Od 2. 11. 2026 archiv nástroj zakazuje** (robots.txt „User-agent: rodokmen – Disallow: /“, HTTP 403),
  `ebadatelna.py` stahovat nesmí (fungují `link`, `a-link` a `snimek` ze snímků uložených z prohlížeče) a brzda
  skripty na soapraha.cz zastaví. Neobcházej to (jiný User-Agent, vlastní skript, fetch). Matriky čti v prohlížeči
  (nejlépe Playwright).
  Tempo aspoň 10 s mezi stránkami, výslovným krokem čekání (SKILL.md, Šetrně k archivům), jen stránky, které čteš,
  žádní pomocníci. Bez prohlížeče
  ať pošle snímky obrazovky uživatel.
- Hledání: Matriky → pole „lokalita“ vyplň obcí bez posledního písmene (`browser_type`) a poslední písmeno napiš
  se `slowly` (teprve to ukáže našeptávač; psaní po písmenech do prázdného pole se připojí k textu „lokalita“). Vyber
  celý název (`.ui-menu-item`, „Obec - obec X - okres Y“), Vyhledat. Seznam knih jedním `browser_evaluate`:
  `[...document.querySelectorAll('table tr')].map(r => [...r.cells].map(c => c.innerText.trim()).join(' | ') + ' | ' + (r.querySelector('a')?.getAttribute('href') ?? ''))`
  (kniha | původce | okres | lokality | roky N, O, Z, indexy | snímků | `/pages/MatrikaPage/matrikaId/<id>`).
- Popis knihy: `https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/<id>` (archiválie
  `…/pages/ArchivaliePage/archivalieId/<id>`) – `document.body.innerText`. „Obecný popis matriky“ uvádí u knih psaných
  po vsích **rozvržení stran** („1–48 Ves A, 49–82 Ves B …“, každá ves může mít vlastní stránkování) – neodhaduj snímek
  podle roku, ale podle stran vsi; je-li rejstřík, začni jím.
  Archiv popis ořezává asi na 250 znaků (konec rozvržení chybí) – úplný seznam vsí je v poli Lokality, zbytek viz
  `matriky.md` (Knihy řazené po vsích).
- **Druh knihy poznáš z obecného popisu, ne z „Register type“.** U knih narození psaných po vsích (litery D, I, H…)
  stál „Register type: the book contains only a register“ a „Births / Index“, ale obecný popis uváděl roky po stránkách
  a paginaci – byly to knihy zápisů. Roky a paginace v obecném popisu = kniha zápisů, i když typ říká rejstřík.
- **Litera z rejstříku** („G 48“, kolonka „Litera“, „Liber VI“) odpovídá poli „Original name“ / „Původní název“ v popisu
  knihy (Žleby: B = narození Vinaře, G = zemřelí Vinaře); popis má i roky → snímek → strana. Číslo knihy v seznamu
  (Žleby 16, 17…) s literou abecedně nesouvisí: knihu podle litery najdeš jen procházením popisů jeden po druhém.
- **Knihy „OÚ“** (Čáslav OÚ 01, oddaní 1875–1928) jsou civilní matriky okresního úřadu: jen sňatky lidí bez vyznání, židů
  a s dispenzí, do roku 1912 jednotky ročně, víc až od 1919. Katolický sňatek v nich nehledej. „Register type: only
  a register“ klame i tady.
- Snímek: `https://ebadatelna.soapraha.cz/d/<matrikaId>/<snímek>` (archiválie `/a/<archivalieId>/<snímek>`, zároveň
  trvalý odkaz, do `odkaz`; šipky „<“ a „>“ v prohlížeči na tuto adresu taky přejdou). Prohlížeč načte celý snímek
  v plném rozlišení. **Ulož ho jednou do mezipaměti a dál pracuj z disku** – archiv už nedostane žádný další dotaz.
  Při listování ulož každý zobrazený snímek hned (uložení archiv nic nestojí) a před dalším krokem se podívej, jestli
  další snímek už nemáš – pak ho čti z disku a v prohlížeči přejdi rovnou na adresu toho, který ještě nemáš:
  1. Už ho máš? `python3 -I tools/cache.py najdi <adresa snímku> --nahled pracovni/nahled.jpg` – vypíše cestu
     a udělá náhled (1600 px), pak prohlížeč neotevírej.
  2. Jinak otevři adresu, počkej na načtení (pár s) a ulož ho (`browser_evaluate` s `filename: "pracovni/ebad.json"`):
     ```js
     () => {
       const im = document.getElementById('scanImage');
       if (!im || !im.complete || !im.naturalWidth) return 'snímek se ještě načítá – zkus to za chvíli';
       const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
       c.getContext('2d').drawImage(im, 0, 0);
       return JSON.stringify({w: c.width, h: c.height, adresa: location.origin + new URL(im.src).pathname.split(';')[0],
                              data: c.toDataURL('image/jpeg', 0.92)});
     }
     ```
     a `python3 -I tools/cache.py uloz pracovni/ebad.json --nahled pracovni/nahled.jpg` (uloží snímek, udělá náhled
     1600 px ke čtení stránky a soubor .json smaže).
  3. Jiný náhled nebo výřez z uloženého snímku bez sítě: `python3 -I tools/ebadatelna.py snimek <matrikaId> <snímek>
     pracovni/x.jpg [nahled] [x0,y0,x1,y1]` (archiválie `a-snimek`), dál `vyrez.py` jako u jiných archivů.
  Bez Playwrightu (Claude in Chrome neumí výsledek uložit do souboru) ať snímek uloží uživatel (snímek obrazovky).
- Starší snímky bývají z mikrofilmu nebo silně vybledlé – výřez dělej s `--kontrast` (`vyrez.py`, `overit.py`;
  viz `matriky.md`, Čtení písma) a poznamenej to v přepisu.
- Svazek do `svazky.json` přes `zapis.py` (Ostatní portály, krok 4, klíč `ebad_<matrikaId>`, archiválie `ebad_a_<id>`).
  Denní údržba portálu kolem 4:44 (asi 2 minuty); večer a v noci bývá nedostupná (zhruba 22:45–0:45 a kolem 2:00).

- **Z praxe (rejstříky a dvoustrany):** rejstřík narozených je řazený podle písmene a uvnitř roku, ne abecedně. Sloupec
  „Matrik“ je římské číslo svazku (tom. IX), „Seite“ číslo strany **knihy** (ne snímku); stránky se číslují po listech
  a snímek = dvě strany. Písmeno N bývá hned vpravo vedle M na téže dvoustraně. Rejstřík oddaných (Oi) uvádí jen příjmení
  ženicha, rok a den, bez strany: zápis hledej půlením po snímcích podle roku (snímek = dvoustrana, 3 zápisy vlevo i vpravo;
  stačí 3–4 náhledy, pak jeden snímek v plném rozlišení). Rejstřík zemřelých často odkazuje jen na „tom. + stranu“
  a kniha zemřelých po 1873 online není; řádek rejstříku ale dá datum, povolání a u žen i místo narození, což stačí
  k ztotožnění. Rejstříky čtou jména nespolehlivě (Petra × Kateřina, Josef × František) a číslo folia v nich nemusí
  sedět: vždy ověř v knize a rok si zkalibruj z nadpisů stran.
- **Sdružené svazky a vlastní knihy osad:** pole „obsah“ (u sdružených rejstříků) říká, na kterých stranách je která obec
  a druh (iN/iO/iZ) – přečti ho dřív, než začneš listovat; svazek N+O+Z+I jde chronologicky a samostatný rejstřík
  narozených v něm nemusí být. Osada může mít v matrice farnosti **vlastní knihu**, takže zápis nenajdeš v hlavní knize
  farnosti: před čtením naslepo ověř seznam knih obce a pole „lokality“. Podle seznamu lokalit v popisu jedné knihy poznáš
  i farnost vsi (obce ve společné knize = jedna farnost), seznam ale bývá neúplný: čti všechny knihy farnosti pro daný
  rok. Popis „General description“ u svazku jen s rejstříkem říká, kde který oddíl leží.
- **Dvoustrana oddaných:** ženich vlevo, nevěsta a svědci vpravo. Výřez pro web dělej přes celou dvoustranu a rámečky
  dva. Jeden snímek může být rozevřený list s vloženým lístkem a tentýž list celý na sousedním snímku: čti z čistšího.
- **HTTP 403 u eBadatelny:** místo obvyklého 429/503 se objeví, i když prohlížeč uživatele stránku otevře (portál chce
  JavaScript a povolená vyskakovací okna). Nástroj ani brzdu neobcházej; požádej uživatele, ať signaturu knihy a rozsah
  let najde ve svém prohlížeči, a mezitím použij ARON (a naopak: oba portály jsou záloha jeden druhého). **Claude in
  Chrome** (rozšíření) 403 obchází a popisy knih jdou stáhnout `fetch` z JavaScriptu v kartě, brzda skillu to ale nehlídá:
  limit hlídej ručně (po jedné, odstup aspoň 2,5 s) a hromadně jen se souhlasem uživatele. `javascript_tool` má timeout
  45 s, delší smyčka musí běžet v kartě na pozadí (`window.__x`) a číst se po částech.

## Mapa matrik a index matrik – `tools/sdileni.py` (jen čtení)

Před otevřením knihy z SOA Plzeň, SOA Praha nebo AHMP se podívej, co už někdo našel: `python3 -I tools/sdileni.py najdi "Obec" rok N|O|Z`
(odhad snímku, kde kniha začíná, poznámky) a `sdileni.py kniha <svazek>` (přečtené zápisy). Zápis z indexu je vodítko, ne doklad,
ověř ho na snímku. Podrobně `sdileni.md`.

## AHMP Praha – jen v prohlížeči (Claude in Chrome)
**Starý katalog katalog.ahmp.cz archiv 30. 11. 2026 ukončil** (oznámení na www.ahmp.cz z 25. 8. 2026; 5. 12. 2026
ověřeno: adresa přesměruje na ověření nového katalogu). `ahmp_search.sh` a `ahmp_scan.py` proto skončí hláškou;
zůstávají jen pro případ, že by archiv starý katalog obnovil. Dřívější použití:
- `bash tools/ahmp_search.sh "Smíchov"` → svazky Sbírky matrik: popis | farnost | (XID, id, počet snímků).
- `python3 -I tools/ahmp_scan.py <XID> <snímek> pracovni/x.jpg [1] [x0,y0,x1,y1]` → snímek (1 = poloviční rozlišení).
- Trvalý odkaz `https://katalog.ahmp.cz/pragapublica/permalink?xid=<XID>&scan=<N>` – archiv slibuje, že staré odkazy
  přesměruje do nového katalogu (zatím neověřeno, jestli i na stejný snímek).

**Nový Archivní katalog `https://digi.ahmp.cz/pragapublica/`** – stejný software jako ZA Opava (platí tamní postup
a pasti: `vysledekDetail` přímou adresou, `showZoomifySeparate`, tlačítko „Uložit obrázek“ nefunguje). Nástroje
nepouští (robots.txt „Disallow: /“, ochrana proti robotům). Úvodní stránka má stejné upozornění na automatizované
prohlížení jako ZA Opava – platí tamní odstavec **Podmínky archivu** (vysvětli uživateli, nech rozhodnout jeho;
jinak čte uživatel sám a posílá snímky obrazovky). Pracuj v **Claude in Chrome** tempem člověka, jen snímky, které
čteš, žádné dávky ani pomocníci; ověření v Chromu uživatele obvykle proběhne bez CAPTCHY (24. 11. 2026).
Hledání: dlaždice **Matriky** (nebo „Sbírka matrik“ na úvodní stránce) a obec
v poli „Místo / Lokalita“; ID snímků a entitu zjistíš jako u ZA Opava. Čti ze **snímku obrazovky přiblíženého
zápisu**; celý snímek složí `cache.py z-chromu` (dlaždice z `digi-images.ahmp.cz` drží Chrome jen **1 hodinu** –
skládej hned po projití stránky). Správnou farnost najdeš podle seznamů na https://www.ahmp.cz/index.html?mid=75
(vnitřní Praha podle čísla popisného, vnější obvody podle obce); odkazy v nich vedou přímo na svazky.
- Pražské matriky 1890–1940 většinou **nemají rejstříky** a farností je mnoho – bez přesného data a farnosti
  (z úmrtí/sňatku nebo od rodiny) je hledání velmi drahé.

## SOA Litoměřice (severní Čechy) – `tools/soal_zoomify.py`
Stejný software jako ZA Opava (Digitální badatelna; Opava ale nástroje už nepouští) – platí i tamní pasti (`vysledekDetail` přímou adresou ukáže jiný
svazek, výstup JavaScriptu bez parametrů v Claude in Chrome).
- `https://digi.soalitomerice.cz/digitalnibadatelna/` má na vstupu automatické ověření (asi 15 s „počítání“, projde
  samo) → knihu a cestu k obrázkům najdi v prohlížeči (Playwright nebo Claude in Chrome), snímky stahuj nástrojem.
- **Hledání:** ikona Matriky a obec do pole **„Místo / Lokalita“** (hlavní fulltext vrací všech ~18 000 matrik), Enter.
  Výsledky všechny najednou (počet na stránku přepni jedním výběrem, neprocházej stránky). Svazek otevři kliknutím
  ve výsledcích a **na detailu ověř signaturu**. Popis knihy uvádí „Územní rozsah“ (obce knihy) – čti ho první.
  Knihy bývají **rozdělené po obcích** s vlastním stránkováním a rejstříkem na konci.
- **Adresy snímků** (záložka snímků, `actualDetailTab=attachmentsImg`) zjisti úryvkem – jen pro snímky, které čteš
  (nejvýš pár najednou), postupně s pauzou 3 s (`browser_evaluate`; na stránce téhož svazku, jinak showZoomify vrací prázdnou odpověď):
  ```js
  async () => {
    const snimky = [1, 50, 120];   // jen snímky, které opravdu čteš
    const ent = document.querySelector('[entityuuid]').getAttribute('entityuuid');
    const ids = Object.fromEntries([...document.querySelectorAll('select.getScanSelect option')].map(o => o.value.split('%20')));
    const out = [];
    for (const n of snimky) {
      if (!ids[n]) { out.push(`${n}: snímek v knize není`); continue; }
      const h = await (await fetch(`/digitalnibadatelna/showZoomify/${ent}/${ids[n]}`)).text();
      if (h.trim().length < 300 && !/images\//.test(h)) { out.push(`${n}: BLOKACE („${h.trim().slice(0, 20)}“) – přestaň na 35 minut`); break; }
      const m = h.match(/https?:\/\/images\.[^"'\s]+?\/images\/[^"'\s]+?\.jpe?g/i);
      out.push(`${n}: ${m ? m[0] : 'adresa v odpovědi nenalezena'}`);
      await new Promise(ok => setTimeout(ok, 3000));
    }
    return out.join('\n');
  }
  ```
  Složka v cestě (`…/images/0046/…`, `…/NAD-856/dao/images/0701/…`) se liší mezi knihami i uvnitř jedné knihy –
  adresu nikdy neskládej, vždy celou z výstupu.
- Snímky stahuj nástrojem: `python3 -I tools/soal_zoomify.py "<celá adresa>" 0 pracovni/x.jpg` (0 = plné rozlišení,
  1 = poloviční, 2 = čtvrtinové na orientaci). Obrázkový server images.soalitomerice.cz cookies nepotřebuje.
- **Obrázkový server omezuje:** při rychlém stahování vrací HTTP 429 (27.–28. 11. 2026 podle upstreamu dejiny-domu-skill,
  odeznělo za 5–25 min). Brzda proto pouští 2 dlaždice za s a nejvýš 150 za 10 min, pak nástroj sám počká (hlásí to);
  celá stránka v plném rozlišení má ~140 dlaždic. Na orientaci ve svazku stahuj zmenšení `1` nebo `2`, dávku pusť na pozadí.
- **POZOR na blokaci aplikace** (obrázky ne): přijde už po 25–100 rychlých krocích (listování výsledky, Zpět, rychlé
  `fetch`). Ohlásí ji stránka „!“ s **HTTP 200** (asi 116 bajtů) – kontroluj obsah, ne stavový kód. Dotazy jen postupně
  (žádné `Promise.all`), pauza aspoň 3 s, vždy jen jedna smyčka; po blokaci 35 minut nic (další pokusy ji prodlužují).
  Pomocníkům to napiš do zadání.
- **Sčítání lidu** (ikona Operáty, okresní archivy kraje): postup v `scitani.md`.

## ZA Opava (severní Morava, Slezsko, Olomoucko, Litovelsko) – jen v prohlížeči, Claude in Chrome
- Pozor na hranici: obce na Litovelsku a Olomoucku patří pod **ZA Opava**, ne pod MZA Brno.
- **Bez prohlížeče to nejde.** Badatelna `https://digi.archives.cz/da/` (stará adresa matriky.archives.cz jen přesměruje)
  má ochranu proti robotům (Radware) a nepouští nástroje ani k obrázkům (robots.txt „Disallow: /“, images.archives.cz
  vrací skriptům 403/404) – `soal_zoomify.py`, curl ani WebFetch, brzda je zastaví. Pracuj jako člověk, jeden
  snímek po druhém, jen snímky, které čteš.
  **Podmínky archivu:** úvodní stránka badatelny uvádí, že aplikace není určena k automatizovanému prohlížení
  a vytěžování dat softwarovými nástroji. Správce skillu to vykládá tak, že jde o hromadné a automatické
  procházení a stahování (skripty, roboti, dávky), ne o čtení jednotlivých snímků, které uživatel vede a jeho
  asistent v jeho vlastním prohlížeči otevírá na jeho pokyn a jeho tempem. Je to výklad, ne svolení archivu:
  řekni ho uživateli i se zněním oznámení a nech rozhodnout jeho. Když nesouhlasí on, nebo to nechceš dělat ty,
  použij jinou cestu (FamilySearch, nebo čte uživatel sám – viz níže); nikdy neskonči bez ní.
  **Prohlížeč: Claude in Chrome** (uživatel ho připojí příkazem `/chrome`) – v uživatelově Chromu ověření obvykle
  proběhne bez CAPTCHY (24. 11. 2026). **Playwright ne:** od listopadu 2026 ho Radware pozná a po CAPTCHA se
  ověření („Verifying your browser…“) točí donekonečna. **Vestavěný prohlížeč aplikace Claude** archiv odmítne hned
  („Anomaly detected“).
  Ověření projde jen v kartě v popředí. Okno aspoň 1400×900, v užším se nezobrazí filtry ani snímek. **CAPTCHU**
  (když přijde, pak zhruba po hodině) **vyřeší uživatel** v okně prohlížeče, ty nikdy.
- **Bez asistovaného prohlížení** (uživatel nechce, Claude in Chrome nemá, nebo to odmítneš): matriky ZA Opava
  jsou i na FamilySearch (níže „Totéž na FamilySearch“), nebo čte uživatel sám – řekni mu svazek (signaturu)
  a číslo snímku, on snímek otevře, přiblíží zápis a pošle snímek obrazovky; ty z něj čteš a zapisuješ jako jindy
  (`vyrez.py` ze snímku obrazovky).
- **Indexy MyHeritage jako rozcestník:** MyHeritage má zindexované matriky ZA Opava (narození, sňatky, úmrtí).
  Detail záznamu ukazuje snímek matriky a z adresy obrázku je vidět signatura svazku a číslo snímku – zápis pak otevři
  a přečti v badatelně ZA Opava. Jen jednotlivé záznamy tempem člověka (`soukromi.md`, Placené a cizí služby), údaj
  z indexu je vodítko, ne doklad.
- Hledej obec a vyfiltruj Matriky (ikona, potom znovu lupa). Hledání vrací i civilní matriky (u obce stovky svazků) –
  filtr „Datum od – do“ (podle začátku svazku, např. 1680–1873) nechá jen církevní. Knihy bývají řazené po obcích
  a na konci mají rejstřík. Vedle farních knih bývají i **druhopisy** („T“ v signatuře, viz `matriky.md`).
  Když pole Signatura „zamrzne“ a vrací pořád předchozí knihu, napiš obec do hlavního fulltextového pole (Enter)
  nebo ji vyber v poli „Územní rozsah“ z našeptávače.
- **Detail svazku nikdy neotvírej přímou adresou `vysledekDetail/<id>`.** Badatelna drží výsledky hledání v relaci
  a taková adresa ukáže N-tý (bez `page` první) výsledek posledního hledání nebo snímky naposledy otevřeného
  svazku – ne svazek z adresy. Svazek otevři trvalým odkazem `https://digi.archives.cz/da/permalink?xid=<id>`
  (id je konec cesty odkazu ve výsledcích, `vysledekDetail/<id>`) – ten ukáže svazek podle id bez ohledu na poslední
  hledání, ale jen v prohlížeči, který už prošel ověřením. Jinak klikni ve výsledcích (ikona snímků v řádku, nebo
  mozaika výsledků a dvojklik na náhled). **Vždy na stránce ověř signaturu a název knihy**, než z ní cokoli čteš.
  Číslo snímku zadané do ovladače prohlížeče někdy ukáže snímek o 1–2 vedle – skutečné číslo je vpravo nahoře, ověř ho
  před čtením i před zápisem do `odkaz`.
- **Seznam svazků a ID snímků si hned ulož** do `pracovni/<svazek>/` – relace po pár hodinách vyprší a výsledky
  hledání platí jen v ní. Na detailu svazku: entita `document.querySelector('[entityuuid]').getAttribute('entityuuid')`
  (u svazků uložených v jiném archivu nemá tvar UUID – nehledej ji regexem), ID snímků jsou hodnoty
  `select.getScanSelect option` (tvar „N%20uuid“). Snímek pak otevřeš kdykoli bez hledání (jediná přímá adresa,
  která na relaci nezávisí):
  `/da/showZoomifySeparate?imageNumberSeparate=N&myEntityUuid=<entita>&myImageUuid=<uuid>`.
- **Čtení: snímek obrazovky přiblíženého zápisu** (výchozí, funguje na všech systémech). Na stránce
  `showZoomifySeparate` přibliž zápis `Z.Viewport.zoomAndPanToView(x, y, 0.5)` (souřadnice originálu, rozměr
  v `Z.imageW`/`Z.imageH`; 1 = plné rozlišení na těžko čitelné místo), počkej 2–3 s, myš odsuň mimo zápis
  (`hover` na okraj okna – jinak je kurzor v obraze) a ulož oblast zápisu: `computer` → `zoom` s `region` a
  `save_to_disk` (ostřejší než celý snímek obrazovky). Soubor z výsledku zkopíruj do `pracovni/` a dál `vyrez.py`
  jako u jiných archivů – přiblížený zápis je zároveň výřez pro web. Dlaždice nestahuj ani neskládej vlastním
  `fetch`/`new Image()` – to jsou dotazy navíc, které prohlížeč sám nedělá.
- **Celý snímek (volitelně, z mezipaměti prohlížeče)** – na rejstřík nebo když se ke stránce budeš vracet. Funkční
  stažení badatelna nemá (tlačítko „Uložit obrázek“ u detailu svazku nic neudělá – chyba skriptu archivu
  `sendInput is not defined`; obraz z plátna prohlížeče vzít nejde, dlaždice nemají CORS). Dlaždice, které si
  prohlížeč snímků načte, ale Chrome drží 10 hodin na disku a `cache.py` z nich snímek složí bez jediného dotazu
  na archiv (ověřeno 24. 11. 2026 na macOS; na Windows má Chrome jiný formát mezipaměti, zatím neověřeno):
  1. Už ho máš? `python3 -I tools/cache.py najdi "<adresa showZoomifySeparate…>" --nahled pracovni/nahled.jpg`.
  2. Otevři snímek **jeho adresou** `showZoomifySeparate…` a projdi stránku po pohledech (`javascript_tool`;
     2,5 s na pohled jako člověk, při polovičním rozlišení 4–6 pohledů):
     ```js
     await new Promise(r => setTimeout(r, 3000));
     const z = 0.5;   // 1 = plné rozlišení (4× víc dlaždic), jen na těžko čitelné místo
     const [W, H, vw, vh] = [Z.imageW, Z.imageH, Z.viewerW, Z.viewerH];
     const sx = vw / z, sy = vh / z, nx = Math.ceil(W / sx), ny = Math.ceil(H / sy);
     const stred = (n, i, s, D) => n === 1 ? D / 2 : Math.min(D - s / 2, s / 2 + i * s);
     for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
       Z.Viewport.zoomAndPanToView(stred(nx, i, sx, W), stred(ny, j, sy, H), z);
       await new Promise(r => setTimeout(r, 2500));
     }
     [Z.imagePath, W + 'x' + H, nx * ny + ' pohledů']
     ```
  3. `python3 -I tools/cache.py z-chromu "<adresa showZoomifySeparate…>" <Z.imagePath> <W>x<H> pracovni/x.jpg
     --nahled pracovni/nahled.jpg` (s `--plne` pro plné rozlišení, když jsi v kroku 2 procházel se `z = 1`). Uloží
     snímek do mezipaměti a do `pracovni/x.jpg`; dál `vyrez.py`. Hlásí-li chybějící dlaždice, zopakuj krok 2; když
     nepřibudou (jiný prohlížeč, Windows), zůstaň u snímků obrazovky.
  Jen snímky, které čteš, žádné dávky celých svazků ani pomocníci na tomto archivu.
- **POZOR na blokování**: rychlé dotazy → CAPTCHA, „operace vyhodnoceny jako
  nestandardní“ nebo „Access blocked“ na 30 minut. Pauza aspoň 10 s mezi stránkami (krok čekání), stránky výsledků neprocházej
  za sebou a nepouštěj smyčky na pozadí ani dávky celých svazků. **Žádný `fetch`** (na `showZoomify`, permalinky
  ani nic jiného) – ochrana proti robotům ho zachytí, u permalinků hned napoprvé; čísla a adresy snímků zjišťuj
  jen běžnou navigací, po jednom.
  - **Denní limit:** oficiální archiv neuvádí; ze zkušenosti asi **50 snímků** (a 200–300 stránek aplikace) za den.
    Pak „Server Exception“ v okně snímku, „Přístup zablokován!“ i na úvodní stránce. Po prvním odmítnutí ten den
    skonči (`python3 -I tools/slusne.py zastav digi.archives.cz "denní limit"`) – druhé odmítnutí blokaci prodlouží.
    Hlášení uživatelů bývají i nižší (20–40 snímků za 2–3 dny) – počítej s rezervou.
  - **„Server Exception“ hned po CAPTCHA** (přesměrování přes `/da/human/verify`) limit není: otevři znovu
    `https://digi.archives.cz/da/` nebo adresu snímku; když to nepomůže, jednou zavři kartu a otevři novou – ověření
    pak obvykle projde samo. Teprve potom ber chybu jako limit.
- **Totéž na FamilySearch:** matriky ZA Opava (sbírka „Czech Republic, Church Books, 1552–1981“, signatury
  `217000010-…`) a pozemkové a gruntovní knihy Opavy a Olomouce („Land Records, 1450–1889“) jsou na FamilySearch
  v plném rozlišení a bez CAPTCHY – dobrá náhrada, když Opava blokuje nebo došel denní limit (postup v oddílu
  FamilySearch níže). Svazek páruj přes „vol. NNNN“ v katalogu FS = inventární číslo ZA Opava (popisky let ve FS bývají
  chybné). **Čísla snímků se liší knihu od knihy** (0, ±1, někde +7 až +8, jinde jiné pořadí listů): před čtením
  z FS porovnej stránku s archivem (folio nebo pagina, rok, aspoň dvě jména), nikdy nepočítej s odhadnutým posunem.
  Do `odkaz` dej snímek, ze kterého jsi opravdu četl.

## MZA Brno (jižní Morava, Acta Publica) – jen v prohlížeči
- Portál `https://www.mza.cz/actapublica/`, bez přihlášení. **Od 2. 11. 2026 MZA blokuje stahovací skripty** (ověření
  Altcha, adresy dlaždic s tokenem) a výjimky nedělá. Skriptem jen hledání knih (níže, brzda 1 dotaz za 4 s, jiné
  adresy MZA brzda zastaví). Snímky jen v jejich prohlížeči: přiblížit zápis a uložit snímek obrazovky. Žádné
  stahování, `fetch` ani skládání dlaždic, žádní pomocníci. **Prohlížeč: Playwright** (uloží snímek do souboru).
  **Vestavěný prohlížeč Claude desktop pro MZA nepoužívej** – podle hlášení uživatelů dostává na snímky 403 i po dni
  pauzy, zatímco běžný prohlížeč projde. Bez Playwrightu ať uživatel otevře snímek ve svém prohlížeči a pošle snímky
  obrazovky sám (celá dvoustrana na orientaci, pak přiblížený zápis – kolečko myši, macOS Cmd+Shift+4,
  Windows Win+Shift+S) a ulož je do `pracovni/`.
- Kniha: `python3 -I tools/slusne.py curl -s "https://www.mza.cz/actapublica/matrika/hledani?typ=obec&search_by_obec=<obec>&page=<n>"`
  → HTML tabulka (číslo knihy, původce, roky N/O/Z, počet snímků, odkaz `matrika/detail/<id>`; číslo knihy ≠ id).
  Výsledky po 20 – projdi i další stránky, než řekneš, že tam obec není. U velkých far jsou samostatné svazky rejstříků (N/O/Z) – začni jimi. Fary založené
  kolem 1784 mají starší zápisy v mateřské faře. Ověření na detailu knihy proběhne samo za pár sekund.
- Detail knihy má „Části matriky“ s rozsahy snímků (narození 1–43, index narozených 43–93, u knih pro víc obcí po obcích).
  Snímek s hledaným rokem odhadni (snímky ÷ roky). Rejstříky uvádějí stranu, ne snímek: přečti čísla stran na 1–2 snímcích
  a dopočítej (vztah bývá lineární, kniha od knihy jiný).
- **Listuj v otevřené stránce** (`viewer.goToPage(n-1)`, šipky) – návrat na už zobrazený snímek jde z mezipaměti
  prohlížeče a MZA nic nestojí. Stránku neobnovuj a adresu snímku znovu neotvírej: nové načtení dostane nový token
  a stáhne všechny dlaždice znovu.
- Prohlížeč je OpenSeadragon v proměnné `viewer`: `viewer.goToPage(n-1)`, `viewer.viewport.goHome(true)` a snímek okna
  (scale css) – rok a měsíc v záhlaví. U nalezeného zápisu odečti z aktuálního snímku okna rohy zápisu a přibliž ho
  úryvkem (browser_evaluate); pak ulož snímek prvního prvku `.openseadragon-container` v rozlišení zařízení do
  `pracovni/mza_<kniha>_<snímek>.png` (Playwright ukládá jen do složky projektu) a dál `vyrez.py` jako u jiných portálů:
  ```js
  async () => {
    const [x0, y0, x1, y1] = [145, 435, 595, 500];   // rohy zápisu na snímku okna (CSS px)
    const vp = viewer.viewport, e = viewer.container.getBoundingClientRect();
    const P = (x, y) => vp.pointFromPixel(new OpenSeadragon.Point(x - e.left, y - e.top));
    const a = P(x0, y0), b = P(x1, y1);
    vp.fitBounds(new OpenSeadragon.Rect(a.x, a.y, b.x - a.x, b.y - a.y), true);
    await new Promise(ok => setTimeout(ok, 5000));
    return location.href;
  }
  ```
- Nezobrazuj celou stránku v plném rozlišení (velké okno) – stovky dlaždic naráz a MZA vrací 503. Tempo u MZA aspoň
  **15 s** mezi snímky, výslovným krokem čekání (SKILL.md, Šetrně k archivům), jen stránky, které opravdu čteš. Když
  ověření nepustí nebo MZA hlásí chybu, skonči a řekni to uživateli.
- **Limit: počítej jen s 10–15 snímky denně.** Limit je na IP adresu – sdílí ho všichni ve stejné síti a platí i pro
  běžný prohlížeč uživatele; každé přiblížení se počítá (stahuje nové dlaždice). Než začneš, vyber s uživatelem snímky,
  které opravdu potřebuješ (rejstřík, odhad snímku podle let), a do limitu se vejdi.
- **Blokace snímků (403/429):** stránka i ověření projdou, ale snímek zůstane bílý a dlaždice vrací 403 nebo 429.
  **Není to pomalé načítání – okamžitě přestaň**, nezkoušej znovu a řekni to uživateli. MZA počítá za delší dobu:
  blokace může přijít hned na první snímek i po dni klidu. Pauza aspoň celý den, pak zkus nejvýš jeden snímek.
  **Jinou síť, VPN ani mobilní data po blokaci nikdy** – stopka platí pro archiv, ne pro připojení.
- Dlaždice vracející **410** není blokace – vypršel token v adrese; stačí znovu otevřít stejnou adresu snímku (`?image=…jp2`).
- Trvalý odkaz = adresa v prohlížeči `…/matrika/detail/<id>?image=<soubor>.jp2` (soubor končí číslem snímku × 10:
  snímek 16 → `…-00160.jp2`). Svazek do `svazky.json` přes `zapis.py` (Ostatní portály, krok 4).
- Doména actapublica.eu MZA nepatří (MZA to potvrdila) – nepoužívej ji, jen www.mza.cz/actapublica. Když MZA nejde
  otevřít vůbec od začátku (ještě žádný snímek, typicky přes VPN), ať uživatel zkusí VPN vypnout – po blokaci ne (výše).
- **Sčítací operáty (1857–1921) nejsou v Acta Publica**, ale v samostatném portálu
  `https://www.mza.cz/scitacioperaty/digisada/search` – jen v prohlížeči, stejná pravidla jako u matrik; postup
  v `scitani.md` (MZA Brno).

## Pražské policejní přihlášky 1850–1914 (Národní archiv) – `tools/policie_prihlasky.py`
- Karty pražských rodin: hlava rodiny, manželka s rokem a místem narození, děti s roky, adresy, někdy místo sňatku.
  Výborné, když rodina žila v Praze a nevíš farnost (pražské matriky nemají rejstříky).
- `python3 -I tools/policie_prihlasky.py Kolar [Jan] [1850] [1870]` – příjmení bez diakritiky (začátek jména), jméno a roky
  narození volitelně. Bez prohlížeče vrátí jen prvních 20 výsledků, proto hledej co nejúžeji.
  Kartu stáhni `policie_prihlasky.py karta <pořadí> pracovni/karta.jpg Kolar [Jan] [1850] [1870]` (stejné hledání; jde i pořadí
  nad 20) – vypíše citaci a trvalý odkaz (`index.php?action=link&ref=czarch:CZ-100000010:874&karton=K&folium=F`).
- **Nepokrývá Smíchov, Vinohrady, Žižkov, Karlín a další předměstí před 1922** (byla to samostatná města). Náboženství karty neuvádějí.

## Matricula (Rakousko, Bavorsko, Polsko…; data.matricula-online.eu) – `tools/matricula_*.sh`
- Bez přihlášení. Seznam knih: `…/de/oesterreich/<diecéze>/<farnost>/?page=N`; snímek knihy `…/<id>/?pg=<snímek>`
  (zároveň trvalý odkaz).
- URL obrázku obsahuje `csrf` a `ctrl` počítané JavaScriptem → je potřeba prohlížeč (Playwright / Claude in Chrome):
  otevři knihu, klikni na stránku (`.docview-pagelink`), URL obrázku vezmi z `performance.getEntriesByType('resource')`
  a stáhni `bash tools/matricula_dl.sh "<url>" pracovni/x.jpg`. Víc stránek: soubor řádků „<snímek> <url>“ → `matricula_batch.sh`.
- Rejstřík najdeš bez prohlížeče: HTML stránky knihy má seznam `labels` s popisky snímků („04-Index Taufe_0001“).
- Vojenské matriky (např. Štýrský Hradec) tam nejsou – jsou v Kriegsarchivu ve Vídni (offline).

## Polsko – Geneteka (geneteka.genealodzy.pl)
- Zdarma dobrovolnické indexy křtů, sňatků a úmrtí po farnostech; hledej ve webovém rozhraní (vojvodství → farnost →
  příjmení). Index je vodítko – skeny často online nejsou (farní nebo diecézní archiv), pak zápis žádej tam.
- **Farní příslušnost se měnila**: obec mohla patřit k sousední faře (Lipowa → Radziechowy do 1896) – hledej i tam.
- Nestahuj hromadně: PTG uvádí „linkujemy, nie pobieramy danych“ (odkazujeme, nestahujeme) a po desítkách rychlých dotazů
  server vrací nefiltrovaná data. Dotazy dávkuj, s pauzami, a výsledky si ověř.
- Jednotlivý dotaz jde i bez prohlížeče: `https://geneteka.genealodzy.pl/api/getAct.php?draw=1&start=0&length=10&bdm=B&rid=B&w=12sl&search_lastname=<příjmení>&search_name=&search_lastname2=&search_name2=&from_date=1850&to_date=1900&exac=1`
  (`bdm`/`rid` B křty, S sňatky, D úmrtí; `w` vojvodství, např. 12sl slezské, 08op opolské) → JSON. Past: `recordsTotal` > 0
  a prázdné `data` – zkus jen jedno příjmení bez křestního jména a užší roky. Stránkování opakuje řádky.
- Skeny některých polských far jsou i na Matricule (výše) nebo FamilySearch (níže).

## FamilySearch (přes uživatelův přihlášený prohlížeč)
- Přihlášení je potřeba i na hledání v indexech. České matriky tam skoro zindexované nejsou (Slovensko ano, hlavně křty).
- Jen když ho má uživatel otevřený a sám nabídne. Z kontextu stránky lze volat JSON API
  `https://www.familysearch.org/service/search/hr/v2/personas?q.surname=…&q.givenName=…&q.fatherGivenName=…&count=20`
  (`fetch(…, {credentials:'include'})`); výsledky v `entries[].content.gedcomx`.
- Užitečné na indexy matrik a hroby (BillionGraves, Find a Grave). Výsledek je vodítko – ověř v matrice.
- Neměň uživateli otevřené karty (po hledání vrať původní adresu). Stránky za Cloudflare neobcházej – ať je uživatel
  otevře sám a pošle snímek obrazovky.
- Snímky filmu (DGS): seznam přes `POST /search/filmdatainfo/image-data` s `{"type":"film-data","args":{"dgsNum":"00…","state":{"i":"0"},"locale":"cs"}}`
  (`images[]` = ARK). Snímek: `https://www.familysearch.org/service/records/storage/deepzoomcloud/dz/v1/<ARK 3:1:…>/$dist`
  (plné rozlišení), malé náhledy `…/image_files/8/0_0.jpg`. **Po ~1000 rychlých požadavcích přijde HTTP 429** a blokace
  na desítky minut – stahuj jen konkrétní snímky, nanejvýš pár za sekundu, hromadné procházení knih nedělej.
- **Slovensko** (sbírka „Slovakia Church and Synagogue Books 1592–1935“; bez účtu FamilySearch to nejde):
  1. **Fara:** katalog `https://www.familysearch.org/search/catalog/results?q.keywords=Farský úrad <obec>` (také
     „Grécko-katolícka …“, „Evanjelická …“). Najde i fary celého okolí – v závorce za farou je obec, pod kterou je
     katalog vede. Hledání podle místa (`q.place`) a maďarské názvy obcí často nenajdou nic nebo stejnojmennou obec v ČR.
  2. **Natočené roky:** v záznamu fary přečti tabulku filmů (`browser_evaluate`, jen text, bez odkazů):
     `[...document.querySelectorAll('tr')].map(r => [...r.cells].map(c => c.innerText.trim()).join(' | '))`
     → Poznámka (druhy a roky) | Film | **DGS**. Název záznamu přeceňuje: „Cirkevná matrika, 1762–1927“ má křty,
     sňatky i úmrtí jen do **1895** (do 1927 jen biřmování). Po ~1895 vedl stát civilní matriky – mladší zápisy jsou
     ve státním archivu nebo na matričním úřadě (na Slovensku státní matriky 100 let od posledního zápisu; církevní knihy v archivu po 90 letech od zápisu), ne online.
  3. **Index je neúplný** (hlavně křty) a jména zkomolená, u dvou křestních jmen bývá jen jedno; `q.anyPlace`
     výsledky nefiltruje, jen řadí. Hledej přes rodiče a bez křestního jména, jinak listuj snímky filmu (DGS výše;
     nejdřív rejstřík „Zoznam krstov A–Z“, bývá na začátku knihy).
  4. **1900–1940:** doklady od rodiny (rodné listy dětí uvádějí i prarodiče), náhrobky a evidence hrobů (Košice:
     gisplan.kosice.sk; cintoriny.sk jen část obcí). Rusíni vedení po 1950 jako pravoslavní mají starší zápisy
     v řeckokatolických knihách.
- **Snímek do projektu (Playwright):** nástroje dostanou od FamilySearch 403, snímek vydá jen přihlášený prohlížeč.
  Uživatel se jednou přihlásí v okně Playwrightu (přihlášení zůstane). ARK snímku je v adrese prohlížeče
  (`/ark:/61903/3:1:…`) i ve výsledcích hledání. Nejdřív `python3 -I tools/cache.py najdi <adresa nebo ark>
  --nahled pracovni/nahled.jpg` – je-li snímek už uložený, prohlížeč nepotřebuješ. Jinak `browser_evaluate`
  s `filename: "pracovni/fs.json"`:
  ```js
  async () => {
    const ark = '3:1:XXXX-XXXX-XXX';
    const adresa = `https://www.familysearch.org/service/records/storage/deepzoomcloud/dz/v1/${ark}/$dist`;
    const r = await fetch(adresa, {credentials: 'include'});
    if (!r.ok) return `HTTP ${r.status} – snímek nejde stáhnout (přihlášení? omezený snímek?)`;
    const b = await r.blob(), bm = await createImageBitmap(b);
    const data = await new Promise(ok => { const f = new FileReader(); f.onload = () => ok(f.result); f.readAsDataURL(b); });
    return JSON.stringify({w: bm.width, h: bm.height, adresa, data});
  }
  ```
  a `python3 -I tools/cache.py uloz pracovni/fs.json pracovni/fs_<ark>.jpg --nahled pracovni/nahled.jpg` (snímek
  v plném rozlišení do mezipaměti i do `pracovni/`, json smaže). Dál `vyrez.py` jako u jiných archivů.
- **Bez Playwrightu (Claude in Chrome neumí ukládat do souboru):** ať uživatel snímek stáhne tlačítkem Download
  (nebo ho se souhlasem stáhneš ty) – soubor přijde do `~/Downloads` jako `<id snímku>.jpg`, chvíli může mít
  příponu `.tmp`. Přesuň **jen soubor s očekávaným názvem**, nikdy „nejnovější soubor ve Stažených“ (je tam i cizí).
  Žádné vlastní přijímače na localhostu ani jiné obcházení ochran prohlížeče.

## Hroby a hřbitovy
- Kde jsou předci pohřbeni, víš z rozhovoru s rodinou (Fáze 1). Fotky náhrobků (jména, data, rodná příjmení) jsou
  cenný pramen hlavně pro 20. století, kde matriky ještě nejsou přístupné.
- Evidence hrobových míst: správa hřbitova (kdo je v hrobě uložen, kdo platí nájem – často žijící potomek);
  řada měst má online vyhledávání hrobů. Mezinárodně BillionGraves a Find a Grave.

## DNNT – díla nedostupná na trhu (ndk.cz): tisk 20. století z domova – `tools/dnnt.py`
Adresáře, ročenky, odborné časopisy a noviny zhruba 1900–2000 jsou v Krameriu NK „private“. Většina z nich má ale
`dnnt: true` – čtenář zapojené knihovny je přečte z domova po přihlášení na **ndk.cz**. Pro dějiny městských domů je to
hlavní zdroj; rodokmenu dají adresáře a ročenky povolání a bydliště předků ve 20. století.
- **Podmínky NDK** (Všeobecné podmínky NDK-DNNT ze 4. 7. 2025, `https://ndk.cz/img/podminky-zpristupneni.pdf`, ověřeno
  14. 12. 2026): jen osobní čtení registrovaného čtenáře zapojené knihovny, z území ČR; stahovat, ukládat, kopírovat
  a šířit je zakázáno, za „robotizované“ vytěžování může NK přístup odepřít (`podminky.md`). Nástroj proto jen hledá
  a dává úryvky; neveřejné stránky čte uživatel sám.
- **Postup s nástrojem:** `dnnt.py hledej 'text_ocr:"Dlouhá 14"' --ulozit dl14` → `dnnt.py kontext <pid> 'slova'`
  (úryvky bez přihlášení) → `dnnt.py ocr pracovni/dnnt/dl14.tsv` (veřejné stránky) → `dnnt.py adresa pracovni/dnnt/ocr
  "Dlouhá" 14 16` (najde i „Dlou-há“). Celý adresář nebo obor nejdřív `hledej` s `--titul`. U předka hledej jménem
  s obcí: `dnnt.py hledej 'text_ocr:(Obec OR Obci) AND text_ocr:(Novák OR Nováková)'`.
- **Veřejně jinde:** `hledej` zkusí neveřejné stránky NK najít v České digitální knihovně (Krameria ostatních knihoven).
  Kde je stejný titul, rok a strana veřejně (třeba v MZK nebo VKOL), přečte ji `ocr` sám; přidá i veřejné nálezy, které NK nemá.
- **Čtecí list:** zbylé neveřejné stránky dá `hledej --ulozit dl14` do `pracovni/dnnt/dl14.html`. Pošli ho uživateli:
  u každé stránky odkaz na ndk.cz, úryvek a políčko, kam vlastními slovy zapíše fakta. Tlačítkem stáhne `dl14_poznamky.tsv`,
  uloží ho do `pracovni/dnnt/` a ty ho přečteš. Poznámka uživatele je `lit` s citací stránky, ne `doc`. Snímky obrazovky
  ani zkopírovaný text z DNNT nechtěj, podmínky kopírování zakazují.
- **Bez přihlášení** je vyhledávání veřejné i pro DNNT stránky (úryvky, test výskytu slova na stránce). OCR text
  neveřejných stran bez přihlášení vrátí 403. Úryvek z vyhledávání je `lit` (čteno z OCR), ne `doc`, a nemusí být
  souvislý text: umí slepit věty ze dvou různých článků téže stránky – souvislost ověř v celém OCR nebo na skenu.
- **Přístup:** uživatel musí být čtenářem zapojené knihovny. Seznam knihoven: `https://ndk.cz/knihinst.json` (311 knihoven;
  sloupce knihovna, způsob přihlášení – eduID / identity NDK, odkaz na vzdálenou registraci, terminálový přístup, kraj,
  obec; 14. 12. 2026). Odkaz na vzdálenou registraci tam mají např. NK ČR a MZK Brno; ostatní knihovny mohou chtít
  návštěvu. Ceny a možnosti ověř na webu knihovny.
- Metadata a nadřazené číslo: `/search/api/v5.0/item/<pid>`.
- Trvalý odkaz do `zaznamy.json`: `https://ndk.cz/uuid/<pid>`. Přepis ze skenu = `doc`; jen z OCR textu = `lit`.
- Užitečné tituly: Adresář Republiky československé pro průmysl, živnosti… (1927–1938, podle oborů), Adresář hl. m. Prahy
  1936, Orientační kniha Velké Prahy 1936/1937 (čp. → adresy), Stavitelské listy (stavební povolení), Právo lidu,
  Národní listy, Lidové noviny, ročenky spolků, Dílo družstevní svépomoci (1933).

## Noviny a ročenky – `tools/anno.py`, `tools/anno_snap.py`, `tools/kramerius.py`
**Kdy se vyplatí:** státní a vrchnostenští úředníci, soudci, učitelé, faráři, důstojníci, vojenští lékaři, notáři,
poštmistři, starostové, podnikatelé – noviny otiskovaly jmenování, přeložení, vyznamenání, penze, konkurzy, oznámení
sňatků a parte (zhruba od 1860). Z toho plyne, **kde člověk kdy žil** → kde hledat křty dětí, sňatek, úmrtí.
A když osoba „chybí“ v očekávaných matrikách (stěhovala se se službou). **Spíš ne:** sedláci a řemeslníci na vsi.
- ANNO (rakouské noviny 1700–1950, i Prager Zeitung, Wiener Zeitung): `python3 -I tools/anno.py '"Johann Nowak"' 1860 1915 [stran] [--snip]`
  – jména **německy** („Johann Nowak“, „Wenzel Dworschak“). Výřez místa: `tools/anno_snap.py <docId> "<dotaz>" pracovni/x.jpg`.
  ALEX a annoshow jsou za Cloudflare – neobcházet.
- Kramerius NK ČR (české noviny, ročenky, adresáře): `python3 -I tools/kramerius.py 'text_ocr:"Jan Novák" AND datum_begin:[1900 TO 1910]'`.
  Jiná knihovna přes Českou digitální knihovnu: přidej `--knihovna vkol|mzk|cuni|vse`. OCR text veřejné stránky:
  `kramerius.py text <pid> 'výraz'`. Které noviny obec zmiňují nejčastěji: `kramerius.py 'text_ocr:Obec' --tituly`.
  Knihy s obcí v názvu (místní dějiny, paměti, vlastivědy): `kramerius.py knihy <kmen obce>` (Žamberk, „Paměti
  žamberské“ → `žamber`). Které strany knihy jsou veřejné, po přihlášení (DNNT) a jen v knihovně: `kramerius.py stranky <uuid>`. Než obrázek z Krameria půjde do výstupu: `kramerius.py autori <pid>` (licence
  „public“ neznamená volné dílo, `reference/podminky.md`).
  Neveřejné stránky 20. století čti přes DNNT (výše).
- **Krajské Krameriusy** mívají víc volně přístupných regionálních titulů (krajské noviny, výroční zprávy škol)
  a méně blokují než NK ČR. Česká digitální knihovna je nemá všechny: přímo se ptá KVK Liberec `--knihovna kvkli`,
  KK Vysočiny `kkvhb`, JVK České Budějovice `cbvk`, SVK Plzeň `svkpk` a MSVK Ostrava `svkos` (`vse` = ČDK i ony;
  Reichenberger Zeitung: NK 40 ročníků, KVK Liberec 79). Když nástroj hlásí, že knihovny zůstaly NEPROHLEDANÉ,
  nález tam není vyloučený: zopakuj později. Odkaz pro lidi `https://<server>/uuid/<uuid>`. Fulltext neskloňuje – hledej i tvary v pádech („v Horní Lhotě“, „z Horní Lhoty“).
  Tempo nejvýš 1 dotaz za 10 s a asi 10 za hodinu (po ~15 dotazech za 20 minut přišlo 403 na hodinu). 403 u titulu
  s licencí DNNT není blokace, jen nepřístupný dokument. Obrázek do výstupu jen po kontrole licence (`podminky.md`).
- Vojenské schematismy: fulltext na archive.org (např. `militrschematis13kriegoog` = 1850).
- **Vojáci 1. světové války – seznamy ztrát** (ANNO, plný text): `python3 -I tools/anno.py '"Příjmení Jméno"' 1914 1919 3 --snip --ztraty`
  (jen `vll` Verlustliste, `vlv` abecední rejstřík s číslem seznamu, `nvv` Nachrichten über Verwundete; jiné listy
  `ANNO_TITLE=ptb,wrz`). Záznam: hodnost, pluk, setnina, **domovská obec, ročník**, raněn/zajat/padl – např.
  „Hromadko Wenzel, Inft., IR. Nr. 98, 4. Marschkomp., Rokosnitz, 1881, Schuß …“. Pořadí je „Příjmení Jméno“, německy
  (Wenzel, Johann) a zkus i bez háčků; shodu potvrď obcí a ročníkem. Běžná příjmení mají tisíce výskytů – hledej
  vzácným příjmením nebo domovskou obcí v německém tvaru. Krajské noviny otiskovaly seznamy padlých okresu.
  Padlí na frontě v domovské matrice zemřelých často nejsou. Kartotéka padlých VÚA je jen v Digitální badatelně MO
  po registraci (stará databáze VÚA už neexistuje).
- **Rizika:** jména se opakují a fulltext šumí („Winter“ = i zima, „Novák“ = nový obyvatel). Ztotožni jen při shodě víc údajů (bydliště,
  funkce navazující na matriku, časová posloupnost). Zdroj je „J“ (jiný pramen) – vodítko a příběh, ne náhrada matriky.
- Výstřižky jsou skvělé na web: ulož do `dokumenty/noviny/`, přes `vyrez.py` a do `dokumenty.json`.
- Pořadí: nejdřív matriky; noviny, když chybí stopa kvůli stěhování, nebo když jde o úředníka/vojáka a chceme příběh.

## Ručně stažené knihy (složka s `obsah.txt`) – kterýkoli archiv
Strojový přístup k ARON a eBadatelně dnes nemusí jít (eBadatelna nástroj zakazuje, ARON občas přestane vydávat snímky
bez hlášky), ruční jde. Ruční stahování je proto **první volba, když uživatel začíná od nuly**: nezná kontext, neví,
ve kterých knihách hledat, a chce mít svazky u sebe. **Má-li už rodokmen a jen ověřuje** konkrétní osoby a zápisy, jsou
lepší cílené dotazy (obec, kniha, roky, snímek) a stahuj jen to nutné, ne celé knihy; dál platí brzda a omezení
strojového přístupu. Na začátku se proto zeptej, v jaké situaci je (začínám × ověřuji hotový rodokmen).

Uživatel knihu stáhne hromadně sám (tlačítko „stáhnout“ na portálu) a dá ji do `knihy/<původní název>/` spolu se
souborem **`obsah.txt`** (popis knihy; na konci odkaz s číslem knihy). Na stránku svazku v archivu **nechoď** – vše
potřebné je v `obsah.txt`. Celé knihy patří do `knihy/` v kořeni projektu (mimo git; úklid `pracovni/` se jich nedotkne);
složku položenou postaru do `pracovni/` `zarad.py` najde také a přesune ji.
- **eBadatelna:** ke stažení snímků musí mít uživatel **založený účet** (přihlášení); bez něj portál celé svazky nevydá.
  Řekni mu to hned na začátku, ať nehledá, proč tlačítko nefunguje.
- **ARON:** účet není potřeba. Na stránce svazku je tlačítko **„Stáhnout všechny snímky“**. Složka se jmenuje
  `CZ_215000010_00190_<apu8>_sign-<signatura>`, snímky `…_NNNNN_sign-<sign>.jpg` (5 číslic od 00001), plné rozlišení
  (asi 1,5× větší než úroveň 1 našeho nástroje). Odkaz v `obsah.txt` má tvar `…/apu/<apu>/dao/<apu>/file/<id>`; klíč
  svazku je prvních 8 znaků apu. Chybí-li v `obsah.txt` plný apu, vezmi ho ze `svazky.json`.
- **Co má `obsah.txt` říct** (stačí zkopírovat řádky „Signature“, „Date from to“, „Localities“, „Scans“ a odkaz, ne celou
  stránku): (1) archiv a portál, (2) identifikátor svazku (eBadatelna `matrikaId`, ARON `apu`, u archivalií
  `archivalieId`) a signatura či název, (3) typ knihy (N/O/Z, rejstřík, nebo druh archivalie: pozemková kniha, kronika),
  (4) roky od–do, (5) farnost a lokality (výchozí stopa, bývá neúplná), (6) počet snímků, (7) URL stránky svazku.
  **Složku bez `obsah.txt` nezařazuj naslepo**: znáš-li jen počet snímků, zeptej se na zbytek.
- **Archiválie z eBadatelny** (pozemková kniha, kronika; odkaz `…/ArchivaliePage/archivalieId/N`): číslo není
  `matrikaId`, klíč je `ebad_a_<archivalieId>` (jako u `ebadatelna.py a-svazek`), ve `svazky.json` pole `typ: "archivalie"`;
  `obsah.txt` má jiný formát než u matrik, přečti ho celý.
  Nástroj bere název svazku a složky z **prvního řádku `obsah.txt`** (u archiválií bývá bez diakritiky a s překlepem v čísle):
  před `--proved` ho přepiš na „Obec – druh knihy, roky“. Archiv uloží `zarad.py` jako „Místo uložení – Archivní fond“
  (např. „SOkA Mladá Boleslav – Farní úřad Krnsko“), popis z pole „Popis archiválie“; počet snímků čte z pole „Snímky“ i „Scans“.

**Seznam knih ke stažení je jediný: `data/ke_stazeni.md`** (tabulka: stav, kniha, roky, snímky, proč, odkaz na matriku, ZIP z
pomůcky). Každou knihu, kterou má uživatel stáhnout, zapiš tam hned a v `todo.md`, `STAV.md` i v chatu na ni jen odkaž;
jinak se seznam rozběhne na tři místa a nedá se z něj poznat, co už je stažené. Odkaz na matriku (s `matrikaId`,
`archivalieId` nebo `apu`) je v řádku povinný, podle něj se řádek odškrtá. Starší projekt soubor nemá: zkopíruj ho ze
skillu (`shared/template/data/ke_stazeni.md`) do `data/`.

Zařazení dělá **`python3 -I tools/zarad.py [knihy/<složka> …]`** (bez sítě, bez složek vezme všechny s `obsah.txt` v `knihy/`
i v `pracovni/`): nejdřív
náhled s klíčem, novým názvem a rozpory (počet snímků × `obsah.txt`, název × `svazky.json`, jiný klíč ve jménu složky);
ukaž ho uživateli, po potvrzení pusť znovu s `--proved`.
U ARON svazku, který už je ve `svazky.json` (název typu „Sbírka matrik Východočeského kraje, sign.: 148 …“, bez obce), nástroj
shodu poznává podle klíče (apu) a signatury z `obsah.txt` a složku pojmenuje z prvního řádku `obsah.txt`; název ve `svazky.json`
můžeš sjednotit na „Lhota 148, sign.: …“ (`zapis.py --sloucit`). U strojové kopie téhož svazku nástroj, je-li v ní jen snímky
a `stahovani.log` a počty sedí, vypíše hotový příkaz `rm -r`: **ten pustí uživatel ve svém terminálu**, automatická kontrola
oprávnění ho Claudovi zamítá i tehdy, když to pravidlo projektu ukládá. **Stejnou knihu staženou podruhé** nástroj pozná: porovná snímky a řekne, že
jsou bajtově shodné (a dá příkaz `rm -r` pro uživatele), nebo kolik se jich liší. Název nové matriky z eBadatelny složí z polí
stránky („Žleby 16, N 1839–1872, původní název D“) a upozorní, když první řádek `obsah.txt` neodpovídá původci (překlep
archivu „Krnska 18“ – oprav první řádek před `--proved`). Nástroj provede kroky 1–5, vypíše strojové kopie a staré cesty
v textech (kroky 6 a 7 děláš ty, nic nemaže), odškrtne řádek knihy v `data/ke_stazeni.md` (je-li soubor v projektu) a `obsah.md` zapíše jako koncept s rozvržením knihy z „Obecného popisu“, který doplň.
Řádek v `ke_stazeni.md` bez odkazu najde podle názvu knihy („Lhota 28“) a odkaz doplní; sedí-li na víc řádků, nechá to na tobě.
Nakonec obnoví **`data/stazene_svazky.md`** (`tools/prehled_svazku.py`): přehled stažených knih po archivech a farnostech,
ve kterém si uživatel před stažením ověří, jestli knihu už má – řekni mu o něm. U archiválie použije klíč
`archivalie_<id>`, je-li už ve `svazky.json`, jinak `ebad_a_<id>`. Postup, který nástroj dělá:
1. Přečti `obsah.txt`. Klíč svazku je číslo z odkazu: eBadatelna `ebad_<matrikaId>`, ARON `aron_<apu8>` (prvních 8 znaků
   apu; ve `svazky.json` je klíč bez předpony, jak ho zapisuje `aron_img.py … svazek`), Porta fontium `pf_<kniha>`.
2. Složku přesuň a přejmenuj na `knihy/<klíč>_<název>_manual/`. Název = část názvu svazku před první čárkou (u svazku, který už
   je v `svazky.json`, pole `svazek`; u nového první řádek `obsah.txt`), bez diacritiky, malými písmeny, mezery a `-`
   jako `_` (např. `ebad_15849_hruby_jesenik_26_manual`). Klíč ve `svazky.json` zůstává bez přípony. Název z `obsah.txt`
   porovnej s `matrikaId`: jednou měl `obsah.txt` chybný název („Zleby-27“), přitom id sedělo.
3. Snímky přejmenuj na `s<n>.jpg` (n bez úvodních nul, podle pořadí).
4. Z obsahu napiš `obsah.md` do složky (rozsah let, co kniha obsahuje, rejstříky a na kterých snímcích).
5. Svazek zapiš přes `zapis.py svazky` s polem **`"upload": "manual"`** (strojově stažené mají `"auto"`). Počet snímků
   ve složce musí sedět s údajem o počtu snímků z `obsah.txt`; nesedí-li, řekni to.
6. Je-li svazek už stažený strojově, **ponech verzi s vyšším rozlišením**, horší smaž až po shodě počtů snímků a po
   diffu toho, co zmizelo (porovnej rozměry snímků), a do `research_log.md` napiš, co se smazalo.
7. **Oprav staré cesty v textech:** po přejmenování zůstanou v `todo.md`, `STAV.md` a deníku staré cesty
   (`pracovni/aron_df66a409/…`). Najdi je a nabídni přepsání (viz `/replace`).
Složky bez záznamu ve `svazky.json` nemají `obsah.md`; vypiš je do `todo.md`, ať se doplní, až bude `obsah.txt`.

**Archivní pomůcka SOA Hradec Králové (NAD 190, PDF asi 4350 stran)** je rejstřík všech východočeských matrik s přímými
odkazy (ARON `apu` a ZIP ke stažení). Její aktuální verze je na ARON
(https://aron.vychodoceskearchivy.cz/apu/fffd3232-0fec-4dbf-80d3-12e461a5ed5c, `OAOZA00190_ZA.pdf`); kopii v projektu
považuj za možná zastaralou. Odkazy jsou anotace v PDF (`pdftotext` je nevypíše). Kniha může začínat na jedné straně
a odkazy na další, u matričních úřadů je kniha už na úrovni 3 a 1 278 knih odkaz nemá (jen badatelna).
Nástroj `pomucka.py` ji rozebere: PDF stáhni ručně z ARON, pak jednorázově
`python3 -I tools/pomucka.py rozbor <pomucka.pdf>` (potřebuje `qpdf` a `pdftotext`: `brew install qpdf poppler`; zapíše
`pracovni/pomucka_190.json`) a hledej `python3 -I tools/pomucka.py hledej "Obec" [N|O|Z] [rok] [--vse]`. Výpis dává ZIP se
všemi snímky a adresu svazku v ARON (apu_id je její poslední část, dál `aron_img.py <apu_id> info`). Výsledky jsou
seskupené podle místa s okresem a farou; má-li jméno víc obcí, výpis to řekne nahoře – vyber podle okresu a fary, ne
první knihu. Nástroj pomůcku
nestahuje a při tvaru, který nezná (odkazy nejsou dvojice ARON a ZIP), skončí, aby nespároval odkazy špatně. Ověřeno
na verzi z 11. 11. 2026: 14 189 knih, 12 911 odkazů, všechny spárované.

## Street View s časovou osou (Google Maps, Mapy.com Panorama) – jen uživatel
Jak dům vypadal v posledních ~15 letech, které online archivy nepokrývají: přístavba, nová okna a omítka, zbořená
stodola, kdy zmizel nápis obchodu. Google má v Česku ročníky asi od 2009 (ikona hodin vlevo nahoře, „Zobrazit další
data“), Mapy.com Panorama starší jízdy (pole „Nejnovější“ → rok; nejvíc ročníků krajská města, celá ČR 2021–2023).
- **Snímky nesmí do výstupu ani se screenshotovat:** Google zakazuje Street View v tisku a PDF i snímek obrazovky
  „for any purpose“, Mapy.com povolují Panoramu jen odkazem nebo přes API a zakazují ji stahovat i analyzovat obraz.
  Proto **neprochází Claude ani v Chromu a nečte screenshoty**: prochází uživatel a slovy popíše, co se mezi ročníky
  změnilo („2011 ještě dřevěná okna, 2019 plastová, stodola zbořená mezi 2012 a 2017“). Ty to zapíšeš s roky.
- Odkaz na dům: `mista.py ruian "Osada čp"` vypíše i odkaz do Street View a Mapy.com na polohu domu.
- Do PDF popis a odkaz (Google: Sdílet → Kopírovat odkaz; ověř, že otevře zvolený ročník). Na web vložené panorama:
  Google Sdílet → Vložit mapu, Mapy.com Nástroje → Sdílet s pevným rokem (iframe). Obličeje a SPZ rozmazané,
  přesto na webu zákazníka jen se souhlasem majitele domu.
- Starší letecké ročníky na Mapy.com jen prohlížet, screenshot smí jen u aktuální letecké a základní mapy
  („Zdroj: Mapy.com“ a copyright z rohu). Letecké snímky do výstupu ber z ČÚZK (`ortofota.py`, CENIA 50. let).

## NCAP, spojenecké letecké snímky 1939–45 (airphotofinder.ncap.org) – jen uživatel
National Collection of Aerial Photography (Historic Environment Scotland): snímky průzkumných letů RAF, USAAF a
dalších spojenců. Česko pokrývá jen asi 35 letů 1943–45 (sbírka ACIU) a část MAPRW, hlavně kolem cílů náletů:
továrny, rafinerie, nádraží, velká města (přesný seznam letů NCAP nezveřejňuje). Pro dům ve vsi daleko od cílů nejspíš nic; starší
české letecké snímky (od 1936) má Archiv ČÚZK (`cuzk_archiv.py lms`).
- **Claude ho neotevírá, ani nástrojem, ani v Chromu:** podmínky webu (čl. 8.1) zakazují jakéhokoli robota
  a automatizovaný nástroj i jen pro přístup. Hledá uživatel sám v Air Photo Finderu (mapa, posunout na obec,
  filtr let 1943–1945); ty poradíš, kde a co hledat, a z jeho popisu zapíšeš zjištění (let, datum, snímek).
- Většina z 30 milionů snímků není digitalizovaná: Scan on Demand podle čísla letu a snímku, placená rešerše
  NCAP £90 předem (nevratně). Mimo NCAP mají ukořistěné snímky Luftwaffe americké Národní archivy (NARA).
- **Obrázek do výstupu jen s licencí NCAP:** osobní užití zdarma, do zprávy (report) £15, do knihy od £55 za snímek
  bez DPH. Bez licence jen zjištění a citace „NCAP, sbírka, let, snímek, datum“.

## Fortepan (fortepan.hu) – jen ručně
Maďarský komunitní fotoarchiv (přes 200 000 fotek amatérů a rodin, 1900–1990), vše CC BY-SA 3.0. Z Česka jen asi
1 250 fotek na 77 místech, hlavně Praha (680) a Brno (200), lázně a výlety 1950–1970; vesnice skoro nikdy (10. 11. 2026).
- Hledá uživatel na fortepan.hu (místa bývají **maďarsky**: Prága), nebo na Commons: Fortepan tam nahrál velkou část
  sbírky (soubory „… Fortepan 12345.jpg“), hledání `Fortepan Obec` v Commons najde i soubory bez kategorie obce,
  které `commons.py` nevidí.
- Smí do výstupu i za peníze: uveďte „Fortepan / jméno dárce, číslo fotky“ a licenci CC BY-SA 3.0.

## Encyklopedie dějin měst (Brno, Plzeň, Ostrava) – `tools/brno_encyklopedie.py`
Encyklopedie dějin města Brna (Muzeum města Brna, MU): hesla domů a staveb (stavební vývoj, majitelé, fotky),
objekty (pamětní desky, Kameny zmizelých), události, ulice (názvy v čase) a osobnosti s bydlištěm.
- `python3 -I tools/brno_encyklopedie.py "Poděbradova" 5` → domy, objekty, události ulice a osobnosti s bydlištěm
  v domě, každý s odkazem; bez čísla celá ulice. Ulice dnešním názvem. `detail <odkaz>` → text hesla a citace.
- **Bydliště hledá jako text:** „Poděbradova 5“ najde i Olomouc, Poděbradova 5 (Elise Munková) a „Pekařská 4“ i 40.
  Bydliště v profilu osoby ověř, než ji k domu přiřadíš.
- Podmínky užití web neuvádí, robots.txt nemá: fakta s citací ano, fotky a delší text jen se souhlasem Muzea
  města Brna.
- **Plzeň** (encyklopedie.plzen.eu) a **Ostrava** (encyklopedie.ostrava.cz) mají stejnou strukturu (domy, osobnosti,
  ulice), ale starší web, který nástroj neumí: hledá uživatel v prohlížeči, nebo otevři heslo, když máš odkaz.

## Místní fotoarchivy měst a spolků – ručně
Města, muzea a spolky mívají vlastní weby s dobovými fotkami po ulicích a domech, mimo eSbírky a Commons. Každý je
jiný, nástroj nemá smysl. Hledá uživatel, nebo jeden dotaz vyhledávačem: „Zmizelá <město>“, „Historická <město>
fotografie“, „<obec> staré fotografie ulice“, „<město> fotoarchiv“. Ověřené příklady (11/2026):
- Historická Třebíč (historicka.trebic.cz → mapa dobových fotek na gis.trebic.cz), Zmizelá Kutná Hora
  (zmizelakutnahora.cz, ulice a náměstí), spolek Veselí přátelé historie (veselipratelehistorie.cz, fotoalba po ulicích
  a měšťanských domech), Olomouc z výšky (UP Olomouc, letecké snímky města 1927–2021).
- Archivy měst: AHMP Sbírka fotografií (~40 tis., část online v Archivním katalogu, hledej adresu nebo čp.,
  `portaly.md` → AHMP), AMO Ostrava (Fotografie v Digitální badatelně), okresní archivy (Sbírka fotografií
  v eBadatelně, Porta fontium – SOkA Cheb, jen nevýdělečně).
- Do výstupu fakta (co je na fotce, rok) s citací a odkazem; fotku jen se souhlasem majitele webu nebo autora.

## Slavné vily (slavnevily.cz) – ručně, pro vily 1900–1945
Web k edici knih Slavné vily (Foibos, po krajích): stránka vily má adresu s čp., stavebníka, architekta, roky stavby
a úvod textu z knihy. Jen vybrané architektonicky cenné vily.
- Hledání (pole Hledej, obec nebo ulice) běží na serveru; robots.txt ho nezakazuje. Stačí jeden dotaz na dům,
  pak stránka vily `/vily/<kraj>/<vila>`. Hledá i v textu: „Zlín“ najde i vily jinde, kde se Zlín zmiňuje.
- Celý text je v knize kraje (citace: autor, Slavné vily … kraje, rok, strana). Do výstupu fakta s citací,
  fotky (Jiří Podrazil a další) a delší text jen se souhlasem nakladatele.

## Heimatbücher (katalog Německé národní knihovny) – `tools/heimatbuch.py`
Vysídlení Němci vydali po 1945 ke stovkám obcí Heimatbücher, Ortschroniken, Häuserbücher a seznamy domů s majiteli
k 1945, často s fotkami statků a plánkem vsi s čísly domů. Vydávaly je Heimatkreise (spolky okresů) a jednotlivci
vlastním nákladem, v malých nákladech; české knihovny je mají zřídka, DNB skoro všechny (povinný výtisk).
- `python3 -I tools/heimatbuch.py "Bleiswedel"` → rok | název | autor | vydavatel | odkaz d-nb.info. **Německý název**
  obce (víc názvů za sebou), u malé vsi zkus i okres (Kaplitz, Prachatitz) – vsi bývají v knize celého okresu nebo
  farnosti. Velké město a stejné jméno v Německu (Schweinitz) dají moc nálezů: nástroj pak nechá jen místopisné
  tituly; co nesedí na Čechy, přeskoč. ⌂ = v názvu domy, majitelé, obyvatelé (Häuserverzeichnis, Hauseigentümer).
- Katalog DNB (SRU) je zdarma a bez registrace, metadata CC0. Kniha: Knihovny.cz (otevře uživatel), meziknihovní
  výpůjčka z Německa v místní knihovně, Sudetendeutsche Bibliothek v Mnichově, nebo antikvariát (zvlášť když
  zákazník bude chtít knihu mít).
- Do výstupu údaje z knihy s citací (autor, název, rok, strana). Kniha je vydaná po 1950 a autorsky chráněná:
  fotky a delší úryvky jen se souhlasem vydavatele (Heimatkreis, dědici autora). Údaje o lidech ověř v matrice
  nebo katastru, psali je pamětníci po letech.
- **GenWiki (wiki-de.genealogy.net), stránka okresu – jen uživatel:** Anubis odmítá Claude-User, Claude ho neotevírá.
  Uživatel zadá do hledání GenWiki německý název obce; stránky mají názvy `Bezirk Prachatitz`, `Gerichtsbezirk …`,
  `Pfarrei …`, vsi `Winterberg (Böhmen)` (stránka jen s názvem vsi často neexistuje). Ať pošle text stránky okresu
  (Ctrl+A, Ctrl+C). Oddíl **Bibliographie** má i brožury vsí, které DNB nemá (Kubohütten, Sablat u Prachatitz),
  **Andere Gesellschaften** Heimatkreis a patronátní město (Ingolstadt pro Prachatitz) s Heimatsammlung (muzeum
  vysídlených). Odkaz „Liste aller … Gemeinden und Dörfer“ dá části obce s německými názvy samot, mlýnů
  a hospod (Pfefferschlag: Holzmühle, Gasthaus Schmied-Jogl), počty obyvatel a faru.
- **Heimatkreise zanikají** (pamětníci vymřeli): kontakty na GenWiki bývají staré (Prachatitz: web zrušen,
  Heimatbrief vycházel 1948–2018). Jestli spolek žije, ověř: web, poslední ročník Heimatbriefu v DNB
  (`heimatbuch.py` s názvem okresu). Živý Heimatkreis má Ortsbetreuer (správce obce: fotky, plánky, seznamy
  domů); dotaz napiš uživateli německy (co hledá, čp., jména). Sbírky zaniklých spolků bývají v Heimatsammlung
  patronátního města, v Sudetendeutsches Museum nebo Sudetendeutsches Archiv (Mnichov): dotaz tam.
- Weby Heimatkreisů (Ortsbilder, Häuserlisten) najde uživatel i přes vyhledávač („Heimatkreis Kaplitz“,
  „<německý název> Häuserliste“).

## Bundesarchiv, Digitales Bildarchiv (bild.bundesarchiv.de) – jen ručně
Fotky, letecké snímky a plakáty německých archivů; z Česka hlavně města v Sudetech 1938–1945 (propagandistické
roty wehrmachtu, ADN), vesnice skoro nikdy: Reichenberg 40, Eger 56, Rumburg 11, Komotau 4, Prachatitz 0 (11/2026).
- Hledá uživatel (pole Suche, **německý název**), stačí jednou: když nic, dál nehledej.
- Do placeného výstupu jen objednaný snímek s poplatkem (publikace přes databázi, „Quelle: Bundesarchiv, Bild …,
  Foto: …“). Zdarma jen soukromě a na nekomerčním webu do 800 px. Fotky z daru Bundesarchivu na Commons
  (CC BY-SA 3.0 DE, „Bundesarchiv Bild …“) smí i do placeného výstupu; najde je `commons.py`.

## Bildarchiv Austria (ÖNB), Polona, Śląska Biblioteka Cyfrowa – jen ručně
Doplňky pro obce s vazbou na Rakousko a Polsko; hledá uživatel (**německý, polský i český název**), když nic, dál nehledej.
- **Bildarchiv Austria** (bildarchivaustria.at, Rakouská národní knihovna): fotky a negativy monarchie, hlavně
  Vídeň a Rakousko; české obce sporadicky. Web picturemaxx bez API, do Europeany fotky českých obcí neposílá.
  Pohlednice ÖNB najde `akon.py`. Snímek do výstupu jen objednaný (ceník Tarifordnung ÖNB, bildarchiv@onb.ac.at).
- **Polona** (polona.pl, Polská národní knihovna): pohlednice a grafika, u Česka nejspíš pohraničí s Polskem (neověřeno). Nástrojům
  spojení odmítá (reset při TLS), Claude ho neotevírá. Licence u každého objektu (volná díla smí do výstupu).
- **Śląska Biblioteka Cyfrowa** (sbc.org.pl): slezské knihy, noviny a pohlednice, nejspíš i Těšínsko a Opavsko
  (Teschen, Troppau; neověřeno). Výsledky hledání vykresluje JavaScript; robots.txt zakazuje jen stahování ZIP. Licence u objektu.


## Ostatní portály – obecný postup
Nástroje pro ně hotové nejsou. Postupuj takto a výsledek zapiš do `STAV.md`, ať to příště víš:
1. Otevři portál v prohlížeči (Claude in Chrome / Playwright, pokud jsou k dispozici; jinak požádej uživatele).
   Najdi fond „Sbírka matrik“ / „Matriky“ a svazek podle obce a let.
2. **Snímek:** většina prohlížečů má tlačítko ke stažení obrázku – ulož do `pracovni/`. Když ne, podívej se v síťovém
   provozu, odkud se načítají dlaždice/obrázky (IIIF, DeepZoom, Zoomify), a stáhni celý obrázek touto cestou – jednotlivě,
   jen snímky, které čteš, a jen když to archiv nezakazuje (`<portál>/robots.txt`, podmínky užití). Krajní možnost: požádej uživatele, ať snímek uloží a dá do `pracovni/`.
3. **Trvalý odkaz** na snímek (tlačítko „trvalý odkaz“/permalink, jinak URL svazku + číslo snímku) dej do `odkaz` v zápisu.
4. Svazek zapiš přes nástroj: objekt `{"archiv": "SOA Třeboň", "portal": "digi.ceskearchivy.cz",
   "svazek": "N Volary 1784–1820, sign. …", "popis": "obce…", "url": "<odkaz na svazek>"}` napiš do `pracovni/_vstupy/svazek.json`
   a spusť `python3 -I tools/zapis.py svazky <klíč> pracovni/_vstupy/svazek.json` (ručně ani skriptem `svazky.json` neupravuj).
5. Dál stejně jako u ARON: `vyrez.py`, `ramecek.py`, přepis, osoby, deník.
6. Když se postup osvědčí, napiš pro portál vlastní malý nástroj podle `portafontium.py` (bez prohlížeče, jen když to archiv nezakazuje)
   a postup zapiš do `STAV.md`. Poznatek zapiš i do `poznamky_pro_skill.md` (pro správce skillu).

## Starší prameny (17.–18. století)
- **Soupis poddaných podle víry 1651** – celé rodiny s věkem, po krajích; edice Národního archivu jako PDF
  (na.gov.cz → Výzkum, publikace → Publikace → E-knihy; na stránce publikace odkaz na PDF – Boleslavsko, Berounsko,
  Loketsko, Plzeňsko, Kouřimsko, Rakovnicko, Čáslavsko, Chrudimsko, Hradecko-Bydžovsko, Bechyňsko…). Svazky jsou
  **volně ke stažení zdarma**, nic se nekupuje ani nepůjčuje – ať je uživatel stáhne (stovky stran, jednotky MB)
  do `dokumenty/soupis1651/`. Postup:
  1. **Nejdřív úvod svazku**: soupis se nezachoval celý. V úvodu edice je seznam panství (a statků), jejichž soupis
     se dochoval (za Boleslavsko jen 11 panství a 27 statků, asi 41 % panství). Najdi panství, kam ves v roce 1651
     patřila (vrchnost uvádějí starší zápisy v matrikách nebo popis obce), a podívej se, jestli v seznamu je. Když není, soupis pro ves nemáš – zapiš to do
     deníku a dál nehledej. Úvod říká i to, jestli se u panství zapsali všichni poddaní, nebo jen část (v některých
     krajích jen nekatolíci) – pak chybějící rodina nic nedokazuje. Soupis je řazený **podle panství, ne podle obcí**:
     stejnojmenná ves může patřit k jinému panství, než čekáš – ověř ji podle sousedních vsí v soupisu.
     Ves rychle najdeš přes **rejstřík míst na konci svazku** (má i německá jména obcí a odkazy „viz“).
  2. **Text z PDF**: `pdftotext -layout -f <od> -l <do> svazek.pdf pracovni/soupis.txt` (jen strany panství).
     `pdftotext` u těchto edic **rozbije diakritiku** (ě → ì, ř → ø, š a ž zmizí úplně), takže hledání „Šaršoun“
     nic nenajde. Hledej proto **část jména bez písmen s diakritikou** (u „Šaršoun“ třeba `grep -i "ar.\?oun"`),
     několik pravopisných variant (s/ss/ß, w/v, y/i, ſ čtené jako f), **německé tvary** příjmení (např. Kwaiser,
     Qweiser) a název vsi. Edice navíc přepisuje dobový pravopis (Šaršoun → „Šaroun“).
  3. **Přečti stránku jako obrázek**, ne z textu: `pdftoppm -f <strana> -l <strana> -r 150 -png svazek.pdf
     pracovni/soupis_s<strana>` a výsledný obrázek si prohlédni. Z obrázku dělej i výřez pro web
     (`vyrez.py`) – text z `pdftotext` jako přepis nepoužívej.
  4. **Zápis do dat:** svazek do `svazky.json` (archiv „Národní archiv – edice Soupisu poddaných 1651“, kraj, rok
     vydání, `url` na PDF), zápis s klíčem např. `soupis1651_<ves>_<příjmení>`, `odkaz` = adresa PDF + „s. <strana>“.
     Soupis je přepis v edici, ne originál; údaj z něj je doložený, ale **ztotožnění s předkem z matrik je obvykle jen
     `prob`** (věk je zaokrouhlený, jména se opakují). `doc` jen když sedí ves, jméno, věk i členové domácnosti
     (manželka, děti) s pozdějšími matrikami.
  `pdftotext` a `pdftoppm` jsou z balíku poppler (macOS `brew install poppler`, Linux `poppler-utils`). Chybí-li
  (častěji na Windows), přečti strany přímo z PDF nástrojem pro čtení souborů (Read umí PDF po stranách, nejvýš 20
  najednou) a obrázek strany pro výřez ať uživatel uloží jako snímek obrazovky do `pracovni/`.
- **Berní rula 1654** – jen hospodáři s půdou; edice a rejstříky v knihovnách (Kramerius/DNNT).
- **Gruntovní (pozemkové) knihy** – převody domů z otce na syna; online jen část: SOA Plzeň téměř vše
  (`portafontium.py`, viz oddíl SOA Plzeň), SOA Praha část,
  **SOA Třeboň** pozemkové knihy velkostatků (jen v prohlížeči: stránka obce → „Pozemkové knihy“; kniha je vidět jen
  u obce, ke které je přiřazená – hledej i u sídla panství), **ZA Opava** urbáře a pozemkové knihy v Digitální
  badatelně (snímky na stejném serveru jako matriky). Část knih z Třeboně a Opavy je i na FamilySearch („Czech Republic,
  Land Records, 1450–1889“). Ostatní archivy spíš badatelna. Fond „Velkostatek <panství>“.
- **Mapy stabilního katastru (1824–43)** – kde stál dům s číslem popisným: ags.cuzk.gov.cz/archiv (Archiv ČÚZK; stará adresa archivnimapy.cuzk.cz už nefunguje).
  Na **císařských otiscích** chybí u části listů barvy a čísla domů. Lepší jsou **indikační skici**: mají čísla domů
  a u pozemků jméno majitele („N. 13“ = patří k domu čp. 13). Dům bez pozemků mimo ves = domkář bez polí.
  Jméno majitele samotného domu bývá jen v písemném operátu (archiv, ne online). Výřezy map patří na web k rodině.
  - **Postup (jen v prohlížeči, služby jsou za tokenem – ten si stránka bere sama, nevypisuj ho):** na ags.cuzk.gov.cz/archiv
    najdi katastrální území, klikni do mapy na obec → „Indikační skici“ (nebo „Císařské povinné otisky“) → ID rastru
    (např. `HRA235018400`). Skica pak jde otevřít přímo: `https://ags.cuzk.gov.cz/archiv/openmap.html?typ=skicic&idrastru=<ID>`
    (list otisku `typ=cioc`); načítá se asi 20 s. ID rastru dá i tlačítko `#btn_skicic` v okně obce. Osada často nemá
    vlastní katastr (Polom → k. ú. Lhota u Dobrušky) – hledej podle sousední obce.
  - **Čtení:** v budově bývá **červeně číslo popisné** a **černě číslo stavební parcely**, na některých skicách naopak –
    urči to na každé skice znovu (číslo shodné se stavební parcelou originální mapy je parcela, druhé čp.); záměna
    přečte celou ves obráceně. Červené číslo na originální mapě ani otisku reambulaci neznamená (`prameny.md`).
    Ověř na pár domech: vrstva pozemkového katastru (archiv_spojene_pk) s adresními body RÚIAN ukáže, na které
    parcele stojí dnešní čp. „N° 35 Příjmení“ u pozemku = patří k domu čp. 35.
    Žlutá stavba spalná (dřevo, došky), růžová nespalná (zpravidla zděná). Popisky bývají vzhůru nohama (výřez otoč o 180°). U měst bývá intravilán prázdný.
    Ulož snímkem obrazovky; ostrý výřez vsi dá i `tools/cuzk_archiv.py export` (přes brzdu, jen výřezy vsí pro rodinu, žádné hromadné stahování listů). Na web dej výřez se zakroužkovaným domem (u rodiny mívají staré mapy velký úspěch).
- **Dnešní adresa domu** podle čísla popisného: RÚIAN (ČÚZK, vrstva AdresniMisto). Pozor, staré centrum mívá od 19. století
  stejná čp., ale předměstí a vesnice čísla přečíslovávaly. Hodí se na „procházku po stopách předků“.
  Stavbu podle obce a čísla popisného najde i nahlizenidokn.cuzk.gov.cz (ověření adresy z dokladu); vlastník je za
  CAPTCHou a je to údaj o žijícím člověku – nezjišťuj ho.

## Oběti 2. světové války
- **Databáze obětí (holocaust.cz, Institut Terezínské iniciativy) – `tools/obeti.py`:** Židé deportovaní z českých
  zemí (a Romové z tábora v Letech): narození, transporty, osud a u mnoha „Adresa/místo registrace v Protektorátu“
  s číslem domu. **Přesné adresy jsou hlavně u Prahy**, jinde často jen obec.
  - **Souhlas:** databáze obsahuje citlivé údaje a při vstupu chce potvrzení podmínek. Potvrdí je uživatel sám
    v běžném terminálu v kořeni projektu (`python3 -I tools/obeti.py souhlas`; `!` v Claude Code nemá vstup z klávesnice;
    platí 30 dní). Claude ho nespouští ani nepotvrzuje. Bez něj nástroj skončí s kódem 4: řekni uživateli, ať ho spustí.
  - Osoba (rodokmen, obyvatel domu ze sčítání): `obeti.py hledat --prijmeni Nováková [--jmeno J] [--bydliste Obec]
    [--rok 1890]` (příjmení i v ženském tvaru), pak `obeti.py detail <odkaz>`.
  - Dům: `obeti.py ulice "Dlouhá" --cislo 7 --cislo 612` hledá podle názvu ulice (celá slova, bez čísla – s číslem
    portál nenajde nic, část slova taky ne), pak čte detail každé oběti a seskupí je podle adresy. Hledej i **starý
    název ulice a stará čísla** (rohový dům má dvě adresy, ulice se přejmenovávaly a přečíslovávaly). Bez `--cislo`
    vypíše celou ulici: sousední domy se hodí jako kontext. Detail = 1 dotaz na osobu, dlouhá ulice → `--max`.
  - Do výstupu jen fakta (jméno, narození, adresa, transport, osud) s citací „Databáze obětí, Institut Terezínské
    iniciativy (holocaust.cz)“ a odkazem na oběť. Dokumenty a fotky ne: patří Národnímu archivu nebo dárcům.
    Prázdný výsledek neznamená, že tam nikdo nežil (databáze má jen oběti, adresa u části chybí). Na web jako
    ostatní citlivé údaje (`soukromi.md`).
- **Arolsen Archives** (collections.arolsen-archives.org): dokumenty o vězních, nuceně nasazených a vysídlených. Vyhledávání
  v prohlížeči, vstupní prohlášení musí odsouhlasit uživatel.
- **Mauthausen – Raum der Namen** (raumdernamen.mauthausen-memorial.org): vězni zemřelí v Mauthausenu, s datem a místem
  narození i úmrtí. Takové údaje jsou citlivé – na web jen se souhlasem rodiny (`soukromi.md`).

## Příjmení dnes a DNA
- **Rozšíření příjmení dnes**: kdejsme.cz (počty nositelů po okresech). Rychle ukáže, jestli je příjmení vzácné a kde
  jsou jeho „hnízda“. Při hledání vzdálených příbuzných vyškrtni vlastní rodinu.
- **DNA** (jen když o to uživatel stojí, a jeho rozhodnutí): autosomální test (MyHeritage, Ancestry) najde bratrance
  do ~5. kolene. **Y-DNA** (FamilyTreeDNA, Y-37 až Big Y) se dědí po meči beze změny. Ověří, jestli dvě linie stejného
  příjmení mají společného předka, a u nemanželského dítěte může shoda s jiným příjmením ukázat otce. Kontakt se žijícími
  příbuznými vždy jen přes uživatele.
Všechno, co jde jen v badatelně, zapisuj do `data/archivni_dotazy.md` (archiv, fond, inventární číslo, co hledat).
