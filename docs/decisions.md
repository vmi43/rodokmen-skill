# Rozhodnutí

## Porta fontium: ponechat náš postup, ne upstreamový zákaz skriptů

**Rozhodnuto 2026-11-05.** `portafontium.py` dál dotazuje portál skriptem, v rozsahu osobního bádání.

**Problém.** Upstream `dejiny-domu-skill` má v `podminky.json` pro `www.portafontium.eu` `dotazy: false`, `obrazky: false`, `vyrez: souhlas` s důvodem „firewall blokuje skripty“. Náš nástroj pracuje a upstream to pokládá za obcházení.

**Ověřeno na portálu 2026-11-05** (robots.txt a https://www.portafontium.eu/terms-of-use):
- `robots.txt`: `Crawl-delay: 10`; `Disallow: /search/`, ale náš nástroj hledá přes `/searching/register`, jiná cesta.
- Podmínky skripty nezakazují. Popisy archiválií smí k nevýdělečným účelům s citací zdroje. Snímky smí mimo portál jen podle § 92 autorského zákona (osobní potřeba, věda, výuka, s uvedením zdroje a adresy).
- Firewall skripty technicky blokuje: bez `User-Agent` vrací 403 a chybí mezilehlý certifikát.

**Varianty.**
- *Náš postup (vyhrál):* brzda 10 s podle `robots.txt` (`slusne.py`), jen osobní bádání. Důvod: podmínky skript nezakazují a uživatel chce stejné metody jako u ostatních portálů.
- *Jako upstream:* nástroj stojí, snímek ukládá uživatel ručně. Zamítnuto jako přísnější, než podmínky vyžadují.

**Vědomá výjimka.** `User-Agent: Mozilla/5.0 (rodokmen)` a doplněný certifikát GEANT TLS RSA 1 obcházejí technickou blokádu firewallu, ne podmínky. Platí jen v rámci brzdy 10 s.

**Důsledek pro `podminky.json` (skill `dum`).** U `www.portafontium.eu` stejná hodnota, jakou dělá nástroj (`dotazy` a `obrazky` povolené jen pro osobní použití), `vyrez: souhlas` a poznámka, že obrázek na veřejný web chce souhlas archivu. Skill se tak nehádá sám se sebou.

## Název skillu: `rodokmen:dum`

**Rozhodnuto 2026-11-05.** Nový skill se jmenuje `rodokmen:dum` (dějiny domu, chalupy, statku), ne `rodokmen:misto`.

**Problém.** Pracovní název „místo“ je dvojznačný: dům, nebo obec jako celek.

**Varianty.** `misto` (zamítnuto: sliboval by i obec, kterou první verze neřeší); `dum` (vyhrál: přesně říká, co skill dělá).

**Důsledek.** Skill pro místo ve smyslu obce je možný v dalekém výhledu jako samostatný skill, nyní není v plánu. Obec dnes řeší `OBEC` a `OBEC_UDALOSTI` v `data/domy.py` skillu `dum` jen jako kontext domu. Název větve `claude/rodokmen-misto-skill-4da757` zůstává, protože se nepřejmenovává.

## Rozsah první verze skillu `dum`

**Rozhodnuto 2026-11-05.** První verze obsahuje jádro a navíc `zdravi.py`.

**Jádro:** `data/domy.py`, web domu a obce, `cuzk_archiv.py`, `podminky.py` + `podminky.json`, `reference/prameny.md`, `reference/texty.md`, rozšíření `mista.py`.

**Později:** `mza.py`, `trebon.py`, `dnnt.py`, `ipr_praha.py`. Jsou vázané na jednu instituci nebo region a zvětšily by plochu k testování.

**Proč i `zdravi.py`.** Kontroluje nástroje proti živým portálům, takže včas ukáže, že portál změnil podmínky nebo začal blokovat (jako u MZA od 2. 11. 2026). Hodí se hned u jádra, které portálové nástroje používá.

## Sledování upstreamu `dejiny-domu-skill`

**Rozhodnuto 2026-11-05.** Změny upstreamu sledujeme skriptem, který stáhne jeho aktuální stav do dočasné složky a ukáže rozdíl proti našim převzatým souborům. Nic z upstreamu se neklonuje do repozitáře.

**Původ v souborech.** V hlavičce každého převzatého souboru je odkaz na původ a commit, ze kterého se přebíralo. Podle něj skript pozná, co se od té doby změnilo.

**Proč.** Bez toho se o opravách a změnách podmínek portálů v upstreamu nedozvíme, dokud je někdo nenajde ručně. Klon do repa zamítnut kvůli pravidlu neklonovat repozitáře.

**Skript.** `scripts/upstream.py` (údržbářský, do projektů uživatelů se nekopíruje; test `tests/podminky/test_upstream.py`) udělá jeden dotaz GitHub compare API od commitu z hlaviček „Původ“ do `master`, vypíše změněné soubory rozdělené na převzaté a ostatní a rozdíly převzatých uloží do dočasné složky. Nic nestahuje do repozitáře. První běh 2026-11-10: `bda6028` → `e6aff7a`, 1 commit, mění se `podminky.json`, `cuzk_archiv.py`, `prameny.md`, `podminky.md` (zatím nepřevzato).

**Rozsah přebírání (uživatel 2026-11-10).** Z upstreamu se přebírá postupně všechno, co nerozbije dřívější rozhodnutí; fronta je v `docs/todo.md`, *Přerušený běh*, položka 11. Zavrženo: přebrat jen nejmenší změnu a zbytek nechat jen v hlášení skriptu.

**Přebráno 2026-11-10, krok (a).** Z `e1cd204` jen detekce prázdného obrázku spojené vrstvy: `prazdny()` v `cuzk_archiv.py` (Pillow volitelně, bez něj False; bílý obrázek se neuloží, vypíše se `listy` a postup `rastry` → `prehled` → `export`) a odpovídající odstavec v `prameny.md`; test `tests/podminky/test_cuzk_archiv.py`. Hlavičky „Původ“ těchto dvou souborů říkají, co je z `e1cd204`, zbytek zůstává na `bda6028`. **Nepřebráno zatím:** vrstva `relief` (DMR 5G, `magick()` pomocník), řádky o Street View, NCAP a ÚAN v tabulce `prameny.md` (vázané na `pamatky.py uan` a `portaly.md`), změny `podminky.json` a `podminky.md`. Patří do kroků (c), (e). Upstream se mezitím posunul na `e1cd204` (6 commitů, 20 souborů).

**Přebráno 2026-11-10, krok (b).** `elipsa.py` z `e1cd204` (označení domu elipsou s popiskem, výstup do `zdroje/` a `vyrezy/` jako `vyrez.py`) a `tests/podminky/test_elipsa.py`. Úprava proti upstreamu: podmínky obrázku hlásí přes `podminky.hlaska_obrazku` stejně jako `vyrez.py`. Zapadá do dat bez změny: `mapy.json` nese příkaz jen jako volný text v `poznamka`, export webu a kontrola to pole nečtou. Věta o nástroji je v `prameny.md` u stabilního katastru.

**Přebráno 2026-11-10, krok (c).** Do `podminky.json` portály `archivnimapy.cuzk.gov.cz` (pravidla jako `ags.cuzk.gov.cz`, včetně výjimek pro indikační skici a letecké měřické snímky) a `geoportal.gov.cz` (jako `gis.cenia.cz`; upstream vojenská mapování nevyjímá, my ano, protože jde o tytéž podmínky CENIA). Test v `test_podminky.py`. **Odloženo na (e):** portály Street View, Mapy.com/Mapy.cz, NCAP, `geoportal.npu.cz` a řádek reliéfu DMR 5G (vázané na `portaly.md`, `pamatky.py uan` a vrstvu `relief`).

**Přebráno 2026-11-10, krok (d).** Upstreamový `kramerius.py` (e1cd204) nahradil náš dřívější stejnojmenný jednoduchý nástroj: je to jeho nadmnožina (hledání v NK včetně výstupu `found N`, na který se spoléhá `zdravi.py`, plus `--knihovna` přes Českou digitální knihovnu, `text <pid>` a `autori <uuid>` s koncem ochrany díla). Úprava: `slusne.py` se u nás zapíná importem, bez `slusne.instaluj()`. Do `podminky.json` přibyly `api.ceskadigitalniknihovna.cz`, `www.ceskadigitalniknihovna.cz` (bez odkazu na `veduty.py`, který nemáme), `kramerius.cuni.cz` a `kramerius.vkol.cz` s textem `jinak` o `kramerius.py`; do `podminky.md` řádky ČDK a Krameria UK/VKOL, do `portaly.md` použití. Test `tests/podminky/test_kramerius.py` 4/4. Živě ověřeno jedním dotazem do NK a jedním do ČDK; `text` a `autori` živě neověřeny (parsování kryje test).

**Postup stahování.** V sandboxu `gh` nejde, funguje `curl` s povolenými doménami `api.github.com` a `raw.githubusercontent.com` (soubory s `[...]` v názvu s `curl -g`).

## Sdílená složka `shared/` v kořeni repozitáře

**Rozhodnuto 2026-11-05.** Společné `tools/`, `reference/` a `template/` se přesunou ze `skills/rodokmen/` do `shared/` v kořeni repozitáře. `skills/rodokmen/` i `skills/dum/` pak obsahují jen `SKILL.md` (a případně `VERZE`). V textu `SKILL.md` se odkazuje přes `${CLAUDE_PLUGIN_ROOT}/shared/...`.

**Problém.** Dva skills mají sdílet nástroje a šablonu. Verze „vše v `rodokmen`, `dum` jen rozdíl“ se špatně spravuje: u každého nového nástroje by se řešilo, kam patří.

**Varianty.**
- *`shared/` v kořeni (vyhrál):* nespoléhá na nic neověřeného; instalace přes `/plugin` funguje (`marketplace.json` má `"source": "./"`).
- *`skills/shared/`:* zamítnuto. Dokumentace Claude Code neříká, zda se složka bez `SKILL.md` ve `skills/` ignoruje, a nepopisuje ani relativní cestu `../shared` z těla `SKILL.md`.
- *Vše ve `skills/rodokmen`, `dum` jen rozdíl:* zamítnuto uživatelem.

**Ověřeno v dokumentaci (2026-11-05, code.claude.com/docs).** Osobní skills se hledají jen jako `~/.claude/skills/<skill>/SKILL.md`; klon repozitáře v `~/.claude/skills/` se nenačte. `${CLAUDE_PLUGIN_ROOT}` se dosazuje v textu skillu.

**Důsledek.** Ruční instalace (README, Varianta B) znamená celý repozitář jako plugin, ne kopii jedné podsložky. Před vydáním ověřit, že `claude --plugin-dir` s tímto repozitářem skills načte.

## Licence a převzaté soubory z `dejiny-domu-skill`

**Rozhodnuto 2026-11-05.** Kód a návody se přebírají s uvedením původu v hlavičce souboru (odkaz a commit). Upstreamový `playbook.md` se nepřebírá: tělo je shodné s naším, liší se jen úvodní poznámka (diff 2026-11-05).

## Jedna společná `VERZE` v `shared/VERZE`

**Rozhodnuto 2026-11-05.** Skills `rodokmen` a `dum` mají jednu verzi: `shared/VERZE` (dřív `skills/rodokmen/VERZE`), shodnou s `plugin.json`.

**Proč.** Plugin má stejně jedno číslo a oba skills sdílí `tools/` i `template/`. Dvě verze by se rozcházely a `novy_projekt.py` si pamatuje jen jedno číslo v `.skill_verze`.

**Důsledek.** `CLAUDE.md` repa a `novy_projekt.py` čtou `shared/VERZE`. Číslo se dál zvedá na stejných třech místech.

## Šablona domu: `shared/template/dum/` a pole `os` (vazba domu na osobu)

**Rozhodnuto 2026-11-10.** Datový soubor domu je `shared/template/dum/data/domy.py`, mimo `shared/template/data/`, takže ho `novy_projekt.py` nekopíruje do každého rodokmenového projektu. Do projektu ho dá až volba pro dům (krok (c) v `docs/todo.md`).

**Vazba osoba ↔ dům.** Držitel a obyvatel v `domy.py` mají nepovinné pole `os` = číslo téže osoby v `data/osoby.py`. Jen jedním směrem (dům → osoba), aby vazba byla na jednom místě. Upstream má vazbu jen textem v `note`; `note` zůstává pro osoby mimo přímou linii.

**Kontrola `os`.** Hotovo 2026-11-10 v `kontrola.py` (funkce `kontrola_domu`, test `tests/kontrola/test_domy.py`): `os` musí být celé číslo a osoba musí být v `osoby.py`; bez `osoby.py` (projekt jen s domem) je každé `os` chyba.

**Skill `dum` neopisuje rodokmen.** Brzda, pomocníci, technické pasti a „co nikdy“ jsou jen v `skills/rodokmen/SKILL.md`; `skills/dum/SKILL.md` na ně odkazuje (pravidlo jednoho místa). Cena: `dum` vyžaduje načtení `rodokmen/SKILL.md`, ověřit při prvním skutečném použití.

## Díl 2 skillu `dum`: co se z upstreamu převzalo a jak

**Rozhodnuto 2026-11-10** (commit upstreamu, ze kterého se přebíralo: `bda6028`).

**Tabulka podmínek je zúžená.** `shared/tools/podminky.json` má 20 portálů, které naše nástroje používají (upstream ~80, včetně portálů nástrojů, které tu nejsou). Ostatní portály se doplní spolu s nástrojem. Neznámý portál `podminky.py` hlásí jako „není v tabulce, ověř podmínky“, nepouští ho tiše.

**`slusne.py` má přednost před `podminky.json`.** `pockej()` nejdřív použije dosavadní `ZAKAZ` (MZA, Třeboň, SOA Praha, actapublica.eu), pak teprve tabulku. Důvod: `ZAKAZ` je přísnější (u MZA smí jen hledání knih) a je ověřené ve starších verzích. Tabulka musí s `ZAKAZ` souhlasit: SOA Praha `dotazy: false` (upstream má `true` podle zákazu jen pro ClaudeBota, ale náš `slusne.py` od 2. 11. 2026 hlásí robots.txt `User-agent: rodokmen / Disallow: /` a 403; sporné, neověřeno znovu), Porta fontium `dotazy` i `obrazky: true` podle rozhodnutí výše.

**Neověřený rozpor s upstreamem (SOA Praha).** Upstream k 8. 11. 2026 píše, že robots.txt zakazuje ClaudeBota, ale Claude-User ne, a nástroj pouští. Náš `slusne.py` ho blokuje podle zjištění z 2. 11. 2026. Nepřepisováno, dokud někdo neověří aktuální `robots.txt` na eBadatelně; zapsáno v `docs/todo.md`.

**`cuzk_archiv.py` bez `platnost.py`.** Z upstreamového `platnost.py` (společné kontroly pro `kontrola.py` a `export_web.py`) se převzala jen funkce `vyrez_sjtsk`, a ta je přímo v `cuzk_archiv.py`. Ostatní helpery se přebírají, až je web domu bude potřebovat. Příkaz `mapa` vypisuje „do `data/mapy.json`“, ale šablona `mapy.json` nemá (přijde s webem domu).

**`mista.py` rozšířen vedle Mapy.com, ne nahrazen.** Přibyly `ruian`, `okoli`, `parcely` (RÚIAN, bez klíče). Upstreamový `mista.py` je jiný nástroj (Nominatim, `hledej`, `pridej` do `mista.json` jinak) a přebírat se nebude; `hledej` proto u nás není a texty na něj neodkazují.

**`zdravi.py` jen pro nástroje, které tu jsou** (ARON, Porta fontium, AHMP, policejní přihlášky, ČÚZK, RÚIAN, Kramerius, ANNO a dostupnost tří obrázkových serverů). Třeboň, SOA Praha a MZA v něm nejsou, protože je `slusne.py` stejně zastaví. Ověřeno živě jen `--jen cuzk,ruian` (4 kontroly OK); zbytek jsem nepouštěl, aby se nezatěžovaly portály (pravidlo o rozsahu testů).

**Návody.** `reference/prameny.md` a `texty.md` jsou přebrané beze změny obsahu s hlavičkou původu; `prameny.md` v hlavičce vypisuje nástroje, které odkazuje a tu nejsou. `reference/podminky.md` je zúžená na portály z tabulky.

## Web domu: volitelná vrstva v naší šabloně (2026-11-10)

**Rozhodnuto uživatelem.** Stránky domu a obce (`obec`, `domy`, `dum/[slug]`) jsou volitelná vrstva v `shared/template/web`, zapnutá přítomností `data/domy.py`. Zavrženo: samostatná šablona `web-dum` (dva weby ke správě a aktualizaci) a doslovné převzetí upstreamového webu (přepsalo by náš `Base`, `index` a styl).

**Jak je to provedeno.** Export domů je samostatný modul `shared/tools/domy_web.py` (+ `platnost.py` s validací odkazů a poloh, původ bda6028), rodokmenový export zůstává v `export_web.py`. `site.json` dostane klíče `village`, `houses`, `maps`, `mapGroups`, `housePlaces`, `houseStats`; místa z `mista.json` jdou do `housePlaces`, aby se nepletla s místy rodokmenu (`places`). Projekt bez `osoby.py` se vyexportuje i sestaví (prázdný `fan.svg`, nabídka bez rodokmenových stránek); běžný projekt dostane `domy.py` kopií šablony. Domy mají vlastní styl `styles/domy.css` načítaný jen z jejich stránek. Obrázky, které portál bez souhlasu nedovoluje zveřejnit, se na otevřený web nekopírují (`podminky.posoud_obrazek`).

**Vynecháno zatím:** `Doplnky` (uživatelské doplňky z upstreamu). Příběhy domu jsou doplněné níže (*Další příběhy*). Mapa a staré mapy jsou doplněné níže (*Mapa domu a staré mapy*), `Gallery` vynechána.

## Založení projektu s domem: `--dum` a `--jen-dum` (2026-11-10)

**Rozhodnuto.** `novy_projekt.py` má dvě volby: `--dum` přidá k projektu `data/domy.py` ze `shared/template/dum/` (rodokmen zůstává), `--jen-dum` navíc nezaloží `data/osoby.py`, takže web má jen obec a domy. Volba jde spustit i dodatečně na existující projekt a upravený `domy.py` nepřepíše (kopíruje se jen chybějící soubor).

**Zavrženo.** Jediná volba `--dum` bez možnosti vynechat rodokmen: kostra `osoby.py` by na webu dělala prázdný rodokmen. Dvojice `--dum` + `--bez-rodokmenu`: dvě volby, z nichž jedna nedává smysl samostatně. `--jen-dum` s `--ukazka` skončí chybou, protože ukázka je rodokmen Novákových (použije se `--dum --ukazka`).

**Ověřeno.** `tests/web/test_novy_projekt_dum.py shared` 9/9; živě `npm install` a `npm run build` rc=0 s ukázkou a čtyřmi domy, z toho dva se stejným čp. v různých částech obce (stránky `dum/1`, `dum/2`, `dum/horni-3`, `dum/dolni-3`).

**Známé zbytky.** Bez `domy.py` se stránky `/domy/` a `/obec/` vyrobí jako prázdné a nelinkované (Astro neumí vynechat statickou stránku); nabídka je skrytá. Případně řešit později přesunem do dynamické cesty.

## Mapa domu a staré mapy (2026-11-10)

**Převzato z upstreamu** (`dejiny-domu-skill`, commit bda6028; původ je v hlavičkách souborů): `components/HouseMap.astro` (Leaflet, OpenStreetMap, přepínač ortofota a katastru ČÚZK), `lib/places.js` (druhy bodů, vzdálenost od návsi), `pages/mapy.astro` (porovnání map vedle sebe nebo prolnutím, přehled všech map). Úpravy: v naší `data.js` se místa z `mista.json` jmenují `housePlaces`; styl porovnání map jsme napsali sami do `styles/domy.css` (upstream ho v souboru, který jsme četli, nemá).

**Kde se mapa ukazuje.** Stránka `obec` (celá mapa, když je poloha obce, domu nebo místa), stránka domu s `lat`/`lon` (zaostřeno na dům), odkaz `Staré mapy` v nabídce a na stránce obce jen když jsou v `mapy.json` mapy.

**Zavrženo.** `Gallery`: stránka domu už ukazuje fotky a dokumenty mřížkou `.docs`, druhá galerie by byla duplicita; vrátit, až bude potřeba skupinová galerie s dvojicemi „tehdy – dnes“. **Vráceno 2026-12-15** do `Fotky.astro` (oddíl „… skupina 6: galerie se skupinami a dvojicemi“).

**Ověřeno.** `npm run build` rc=0 s ukázkou, čtyřmi domy a dvěma mapami ve skupině; vznikly `/mapy/`, `/obec/` a `/dum/*` s mapou, odkaz v nabídce a na obci je. **Neověřeno:** vzhled a chování mapy v prohlížeči (Leaflet běží až v prohlížeči), prolínání map. **Pozor:** `housePlaces` vychází z celého `mista.json`; v projektu s rodokmenem se na mapě domů ukážou i místa předků jako „Další místa“. Rozhodnout, až se to ukáže na skutečném projektu.

## Další příběhy: `pribeh_<slug>.md` a `pribehy/[slug]` (2026-11-10)

**Rozhodnuto.** Převzat upstreamový mechanismus: `data/pribeh_<slug>.md` → `/pribehy/<slug>/`, frontmatter `title`, `lead`, `poradi`, `obdobi`; seznam jde do `site.json` → `config.dalsiPribehy`, texty do `src/generated/pribehy/` (osiřelé se při exportu mažou). Slug `cp<adresa domu>` přidá na stránku domu tlačítko „Přečíst příběh domu“, `obec` tlačítko na stránku obce. Hlavní příběh `pribeh.md` zůstává; `/pribehy/` pod ním vypíše další příběhy, a když `pribeh.md` není, ukáže jen seznam (`config.maHlavniPribeh`). Odkazy `/dum/…` v příbězích kontroluje export jako u `pribeh.md`.

**Zavrženo.** Upstreamový rozcestník s kartami a galerií (`obrazek`, `skupina`, `par`) – galerii jsme vynechali už dřív a kvůli obrázkům by bylo nutné napojit `posoud_obrazek`. `Doplnky` zůstávají vynechané. Příběh uvedený v `dum[slug]` z pole `pribeh` v `domy.py` zůstává jako krátký text přímo na stránce domu; delší příběh patří do `pribeh_cp<adresa>.md`.

**Ověřeno.** `tests/web/test_export_domy.py shared` 13/13; živě `npm install` a `npm run build` rc=0 s ukázkou, domem a příběhy `cp1` a `obec` (tlačítka na `dum/1` a `obec`, seznam na `/pribehy/`). **Neověřeno:** vzhled v prohlížeči.

## Přebírání upstreamu, krok (e): `commons.py`, `geolab.py`, `pamatky.py` (2026-11-10)

Upstream je teď na `32bef07` (9 commitů za naším základem `bda6028`). Přebrané soubory a pomocné moduly `vzdalenost.py` a `nazvy.py`
(oba krátké, jinde u nás nejsou) mají v hlavičce původ a commit `32bef07`; jedinou úpravou je `import slusne` místo
`slusne.instaluj()` (u nás se brzda zapíná importem). Do `podminky.json` přibylo 13 portálů, které tyto nástroje používají
(Commons, Wikidata, Geolab, Památkový katalog, geoportál a MIS NPÚ) a portály, které nástroje zakazují (Google, Mapy.com, Mapy.cz,
NCAP). Zbylých 44 upstreamových portálů se **nepřebralo**, protože patří nástrojům, které tu nejsou (`mza.py`, `trebon.py`, `dnnt.py`,
`ipr_praha.py`, `esbirky`, `ddb`…); tabulka má podle svého záhlaví obsahovat jen portály, které naše nástroje používají.
Odkazy na `mis.py` a `ortofota.py` v převzatých textech jsme přepsali na existující nástroje. Nepřebral se `tests/test_nastroje.py` (1 228 řádků pro
nástroje, které tu nejsou); z něj jsou jen testy `zapis.py`.

**`zapis.py` převzat celý** (náš byl starší podmnožina): zámek mezi procesy (`pracovni/.zamky/`), příkaz `denik` s číslem řádku
přiděleným pod zámkem, soubory `mapy` a `web`, odmítnutí neplatného Unicode a běhu ze složky skillu. Upstream tvrdí, že přes
`zapis()` zapisují i ostatní nástroje; u nás to neplatí (`ebadatelna.py`, `mista.py` zapisují po svém, bez zámku), věta v záhlaví je
opravená. Sjednotit je otevřená možnost, ne rozhodnutí.


## `User-Agent` pro Wikimedii (2026-11-10)

`commons.py` se Wikimedii představuje vlastním `UA_WIKIMEDIA`: `rodokmen-skill/<verze ze shared/VERZE> (https://github.com/vmi43/rodokmen-skill; …)`. Wikimedia chce od klientů API identifikaci s kontaktem a bez ní vrací 403 (`www.wikidata.org` ho dal 10. 11. 2026). Kontaktem je adresa repozitáře, **ne osobní e-mail** (rozhodl uživatel 10. 11. 2026, návrh potvrzen).
- Zavrženo: změnit společné `slusne.UA`. Některé archivy odmítají cokoli jiného než „Mozilla/5.0 (…)“ a SOA Třeboň blokuje jméno „rodokmen“, takže by změna rozbila jiné portály. UA se mění jen v `commons.py`, ostatní nástroje zůstávají na `slusne.UA`.
- Oprava dřívějšího zápisu: 403 nedostal „Mozilla/5.0 (rodokmen)“. `commons.py` poslal výchozí UA urllibu a `slusne.UA` do `urllib` nejde.
- Test: `tests/podminky/test_commons.py` (`UserAgentTest`, bez e-mailu, s verzí a adresou, `api()` ho opravdu posílá), 15/15.

## Přebírání upstreamu, krok (e) dokončen: `mista.py`, `relief`, `--bez-webu`, ruční portály (2026-11-10)

Porovnáno proti `32bef07` (upstream je `vzoha/dejiny-domu-skill`; `sarsonj` je jen náš remote `upstream`, ale soubory z něj `raw` nevrací). `scripts/upstream.py` se na `api.github.com` opakovaně sekl (`IncompleteRead`), proto se soubory brali přímo přes `curl -g`.
- **`mista.py`:** funkce společné s upstreamem jsou shodné. Přebráno jen `odkazy_panorama` a jeho výpis v `ruian` (Street View a Mapy.com na polohu domu, prochází jen uživatel). **Nepřebráno `obec_nebo_poloha` a `POLOHA`**: v upstreamu je nikdo nevolá. `hledej` a Nominatim zůstávají nepřevzaté (viz *Díl 2*).
- **`cuzk_archiv.py`:** vrstva `relief` (DMR 5G, CC BY 4.0, smí do PDF i na web) a pomocník `magick()` (náš duplicitní blok v `adresy()` ho teď volá).
- **`novy_projekt.py --bez-webu`:** web se nezaloží ani neaktualizuje; další běh bez volby ho doplní, běh s volbou na projekt s webem ho nesmaže.
- **`prameny.md`:** řádky Street View, NCAP, Fortepan, `pamatky.py uan` v řádku AMČR a odstavec o reliéfu. **`portaly.md`:** sekce Street View, NCAP, Fortepan (beze změn, s původem v hlavičce); ostatní domovní portály z upstreamového `portaly.md` (veduty, Ostrava, Europeana…) se nepřebírají, jejich přehled drží `prameny.md`.
- **Už bylo hotové:** `data.md` (věta o `zapis.py denik`), `SKILL.md` tabulka u `zapis.py denik`, `podminky.md` řádek reliéfu.
- Testy: `test_mista.py` (2), `ReliefTest` v `test_cuzk_archiv.py` (6 celkem), `--bez-webu` ve `test_novy_projekt_dum.py` (12 z 12); aktualizace, kontrola, export domů a ostatní `tests/podminky` rc=0.

## Přebírání upstreamu, krok (f): `slusne.py` a SOA Praha (2026-11-11)

- **Rozdíl upstreamu:** `slusne.py` se mezi `bda6028` a `e1cd204` změnil jediným řádkem (`LIMITY["kramerius.vkol.cz"] = (5.0, 0.5)`, VKOL dal 403 po 4 rychlých dotazech na OCR). **Nepřebráno:** naše nástroje na `kramerius.vkol.cz` přímo nesmí (`podminky.json`, VKOL jde jen přes Českou digitální knihovnu v `kramerius.py`), takže limit pro tento web by se nikdy neuplatnil. Soubor zůstává bez změny a bez hlavičky původu.
- **SOA Praha ověřeno 2026-11-11:** `https://ebadatelna.soapraha.cz/robots.txt` (HTTP 200) dál obsahuje `User-agent: rodokmen` / `Disallow: /` (vedle ClaudeBot, GPTBot, Amazonbot; ostatní roboty mají zakázané jen `/d/` a `/a/`). Upstreamové tvrzení, že zakázán je jen ClaudeBot, se našeho nástroje netýká, protože se představuje jako `rodokmen`. **`ZAKAZ["soapraha.cz"]` v `slusne.py` i řádek v `podminky.json` zůstávají beze změny**, `ebadatelna.py` dál stojí; stahuje jen prohlížeč uživatele.
- Ověřilo se jedním `curl` na `robots.txt` a stažením dvou verzí upstreamového `slusne.py` ze `raw.githubusercontent.com`; žádný dotaz na eBadatelnu mimo `robots.txt`.

## Živé ověření převzatých nástrojů a `strop_dlazdic` (2026-11-11)

- Mimo sandbox prošly `commons.py`, `pamatky.py uan` a `geolab.py export`. V sandboxu se větší odpovědi přerušují (`IncompleteRead`), proto se živé ověření pouští mimo něj, po schválení.
- `geolab.py` (převzatý v kroku (e)) volal `slusne.strop_dlazdic`, kterou náš přepracovaný `slusne.py` neměl; export padal na `AttributeError`. Funkce a `MAX_DLAZDIC = 3000` jsou doplněné z upstreamu (`bda6028`), beze změny našeho `ZAKAZ`, brzdy a mezipaměti. `tests/podminky/test_geolab.py` kontroluje přes `ast`, že každé volání `slusne.<jméno>` v `shared/tools/` existuje; poučení: u převzatého nástroje ověřit i funkce, které volá z našich sdílených modulů, ne jen jeho vlastní běh.

## Poznámky z uživatelova projektu: co se zapracovalo a co ne (2026-11-11)

**Rozhodnuto s uživatelem:** poznámky z projektu (`poznamky_pro_skill.md`) se zapracují před přebíráním upstreamu `rodokmen-skill`; pořadí: opravy kódu, návody, pak větší nástroje zvlášť. Víc než třetina poznámek už ve skillu byla (`SAME` v exportu a vějíři, `mista.py nova`, kmotři, `Containerfile` na UBI, kontrola svazku v `kontrola.py`, `ramecek.py --vyrez`, `upload: manual`, sňatek ve farnosti nevěsty).

**Odchylky od návrhů v poznámkách.** (1) `--rozsah` je podpříkaz `aron_img.py <apu> rozsah <od-do>`, ne přepínač, aby seděl k ostatním podpříkazům; stejný nástroj pro `ebadatelna.py` se nedělá, protože ho archiv od 2. 11. 2026 zakazuje. (2) Počet snímků u svazků v `aron_search.py` jde jen přes `--sken` (jeden dotaz na svazek, nejvýš 40), protože výpis ARON počet skenů neobsahuje. (3) Klíč archivalií z eBadatelny je `ebad_a_<archivalieId>` (jak ho zapisuje `ebadatelna.py a-svazek`); `zarad.py` ale použije `archivalie_<id>`, je-li už ve `svazky.json` (tvar z uživatelova projektu), takže existující projekt se nerozbije. (4) Poznámka o hlídači sítě se ověřila: `hlidac_site.py` kontroluje spuštěný příkaz, text `curl` v `grep` ani v heredocu ho nezastaví; návod to jen říká. (5) Zkušenost s aliasy `.2` a `.3` v `tests/brzda/README.md` je uvedená jako zkušenost uživatele, ne jako ověřená u nás (test na `.5` jsme nepustili).

**Nepřevzato:** příručka písma a úprava obrazu (uživatel ji jen zkoušel, bez výsledku); Kraken a cizí AI modely na kurent jsou v `matriky.md` jako negativní zkušenost.

**`zarad.py` (2026-11-11).** Nástroj na zařazení ruční dávky (`shared/tools/zarad.py`, test `tests/podminky/test_zarad.py`, 7 případů). Náhled je výchozí, změny jen s `--proved`; nic nemaže (strojové kopie jen vypíše), rozpory (počet snímků, název × `svazky.json`, klíč ve jménu složky) složku zastaví, `--ignoruj-pocet` povolí jen rozpor v počtu. Zapisuje do `svazky.json` přes `zapis.py --sloucit`, takže stará pole záznamu zůstanou. Nevyzkoušeno na živých `obsah.txt` mimo vzorky z uživatelova projektu (eBadatelna archiválie a matrika, ARON); u ARON `obsah.txt` počet snímků neuvádí, takže se kontroluje jen proti `svazky.json`. Pomůcka NAD 190 a dávkové stahování zůstávají v `docs/todo.md`.

**`pomucka.py` (2026-11-11).** Nástroj na Archivní pomůcku NAD 190: `rozbor <pdf>` a `hledej <obec> [N|O|Z] [rok] [--vse]`, test `tests/podminky/test_pomucka.py` (4 případy, bez PDF). Vychází z rozboru uživatele (`pomucka_parse.py`, `hledej_pomucku.py`), ale odkazy bere přes `qpdf --json` v pořadí stránek a anotací; pořadí objektů v `qpdf --qdf` pořadí v textu neodpovídá (první pokus selhal na 27. odkazu, kontrola dvojic ARON a ZIP to chytila). Varianta (a) bez stahování: PDF se stahuje ručně, protože přímá adresa souboru z dostupných podkladů není známá a stahování by šlo přes brzdu; hledání je lokální. Výstup shodný s uživatelovým JSON (14 189 knih, 12 911 odkazů, `==`). `qpdf` a `pdftotext` jsou závislost, nástroj bez nich skončí s návodem k instalaci. Dávkové stahování zůstává v `docs/todo.md`.

## Přebírání sarsonj/rodokmen-skill 0.10.0 (2026-11-11)

Základ `bc6cd33` (0.8.2), upstream `0fb0c03` (0.10.0), 64 souborů. Rozhodnuto s uživatelem po rozboru po souborech:
- **Cloudflare přebrat jako výchozí zveřejnění webu**; Netlify a náš `Containerfile` na UBI zůstanou jako další možnosti, upstreamový nginx a Docker se nepřebírají. Důvod: Netlify zdarma vystačí asi na 20 nasazení měsíčně (neověřeno).
- **`verze.py` převzít s úpravou** na `vmi43/rodokmen-skill`, id pluginu `rodokmen@rodokmen` a cestu `shared/VERZE`; bez úpravy by hlásil novou verzi podle cizího repozitáře.
- **`playbook.md` smazat, nahrazuje ho `metodika.md`** (česky, MIT; zmizí výjimka v `LICENSE`, odkazy na 7 místech se převedou). Stopa: playbook se vědomě nepřebíral ani neudržoval dál, protože ho upstream nahradil metodikou.
- **`SKILL.md` zeštíhlit**: Fáze 0 do `instalace.md`, import stromu do `data.md`; naše přidané pasáže (`zarad.py`, `pomucka.py`, brzda, dům) zůstanou.
- **Číslo vydání 0.9.1** (uživatel zvolil proti doporučení 0.10.0): plynulá řada našich verzí; upstreamová čísla 0.9.0 a 0.10.0 mají jiný obsah, v `CHANGELOG.md` uvést, které upstreamové verze obsahuje.
- **Ostrý výřez indikační skici v `portaly.md` nepřebírat** (upstream ho stahuje přes `fetch` ve stránce, mimo brzdu); odkázat na `cuzk_archiv.py`. Opravu čtení barev čísel převzít (rozpor `portaly.md:555` × `prameny.md:191`).

### Krok 2 přebírání: `verze.py` a pojistka verze (2026-11-11)

- **`shared/tools/verze.py` převzat a zjednodušen.** Dotazuje se na `vmi43/rodokmen-skill`, hledá plugin `rodokmen@rodokmen` a jeho složku `shared/`. **Větev „ručně nakopírovaný skill v `~/.claude/skills/rodokmen`“ je vypuštěna**: po přesunu do `shared/` takto nainstalovaný skill nefunguje (viz README, varianta B), takže nová verze se vždy radí přes `claude plugin update rodokmen@rodokmen`. Stopa: upstream tuto větev a test k ní má.
- **`novy_projekt.py`**: `_python_windows()` vrací vždy `sys.executable`; `nastaveni()` čte JSON s BOM (`utf-8-sig`); `zkontroluj_verzi()` odmítne aktualizovat projekt novější než skill.
- **Testy**: `tests/verze/test_verze.py` (20/20, bez případu ručního skillu), `test_hlidac.py` 83/83 po sloučení upstreamových případů (`git merge-file`), `test_hook_windows.py` 3/3.
- **`SKILL.md` ještě `verze.py` nevolá** – přijde v kroku 5 (zeštíhlení), spolu s textem, kdy ho Claude spouští na začátku konverzace.

### Krok 3 přebírání: Cloudflare, oprava nginx a `podminky.json` (2026-11-11)

- **Cloudflare převzat** (`worker.sablona.js`, `scripts/nasadit_cloudflare.mjs`, `scripts/npx.mjs`, změny `overit.mjs`, `package.json` skript `nasadit-cloudflare`, `.gitignore`, `.dockerignore`, `cloudflare_files()` v `export_web.py`, `tests/web/test_cloudflare.py` 34/34, `test_overit.py` 13/13). Netlify i `Containerfile` zůstávají. `export_web.py` se slučoval `git merge-file` (dva střety, vyřešeno: náš `os.path.exists(osoby.py)` s `utf-8-sig`, upstreamová regulární výrazová oprava dvojího `default`); převzaly se tím i další drobné opravy upstreamu v něm (BOM, číselná odpověď, zástupná matka, shodné názvy rodů, `SAME` bez cíle).
- **Nginx: upstreamové soubory se nepřebraly** (`Dockerfile`, `nginx.sablona.conf` do `conf.d`), **jediná oprava ano**: do naší šablony `map_hash_bucket_size 128;`. Ověřeno v `ubi9/nginx-126` přes Podman: bez řádku `nginx -t` selže („could not build map_hash“ u 64znakového otisku), s ním projde. Chyba tedy v kontejneru s ochranou odpovědí existovala. `tests/web/test_nginx.py` převeden na Podman/UBI (10/10).
- **Nalezená vlastní chyba vydání 0.9.0:** `novy_projekt.py` kopíroval do `tools/` jen `.py` a `.sh`, takže `podminky.json` v projektu chyběl a `podminky.py` (a tím `slusne.pockej`) zastavil každé stahování a export otevřeného webu s „Tabulka podmínek chybí“. Opraveno seznamem `DATA_NASTROJU`; nový případ 22 v `test_aktualizace.py` (22/22). Existující projekty se opraví aktualizací (`novy_projekt.py` na stejnou složku). Patří do `CHANGELOG.md` 0.9.1 jako oprava.
- **Neověřeno:** skutečné nasazení na účet Cloudflare (potřebuje přihlášení uživatele), vzhled webu v prohlížeči.

### Krok 4 přebírání sarsonj/rodokmen-skill: `playbook.md` → `metodika.md` (2026-11-11)

- **`shared/reference/playbook.md` smazán, nahradila ho česká `shared/reference/metodika.md`** převzatá beze změny z `upstream/HEAD` (`0fb0c03`, MIT). Zmizela výjimka z licence v `LICENSE` a v `README.md` (strom souborů, odstavec Licence).
- **Stopa:** playbook byl anglická rešeršní zpráva bez uvedeného autora (stav 2026-10-09), vědomě se nepřebíral ani neudržoval dál; vrátit by se mohl omylem z upstreamu `dejiny-domu-skill`, který ho ještě má.
- **Odkazy převedeny ručně, ne slepě:** `portaly.md` a `matriky.md` (§2 → kapitola Prameny mimo ČR), `skills/rodokmen/SKILL.md`, `skills/dum/SKILL.md`. Věta v `matriky.md` „Pomocníci a OCR/AI čtou písmo chybně (`playbook.md` §1 bod 10)“ zůstala bez odkazu, protože `metodika.md` to netvrdí.

### Krok 5 přebírání sarsonj/rodokmen-skill: zeštíhlení `SKILL.md` (2026-11-11)

- **Fáze 0 přesunuta do `shared/reference/instalace.md`** (základ upstream `0fb0c03`, `SKILL_DIR` → `SHARED_DIR`). Naše doplňky zůstaly v návodu: `--bez-webu`, výpis „NEZAPSÁNO“ při sandboxu a pravidlo, že `git` v sandboxu nesmí do `.git`. V `SKILL.md` zbyl odstavec s odkazem a zkratkou pro Windows.
- **Import rodinného stromu přesunut do `data.md`** (nová sekce „Import rodinného stromu (Fáze 1)“, text upstreamu); ve Fázi 1 zůstal jen odkaz.
- **Na začátku konverzace se volá `verze.py`** (dosud ho `SKILL.md` nevolal): výsledky `NOVA_VERZE_SKILLU`, `PROJEKT_NOVEJSI`, `SKILL_NEZJISTEN`, `AKTUALIZUJ_PROJEKT`; náš text o `--bez-webu` a hlídači zůstal. Záložní cesta přes `slusne.py`, když hlídač kontrolu zamítne.
- **Výsledná velikost `SKILL.md` je 34 KB** (bylo 39,8 KB, upstream 23 KB). Dál se nezkracuje: zbytek jsou naše pasáže (`zarad.py`, `pomucka.py`, brzda, pomocníci, dům), které upstream nemá.
- **Neověřeno:** že Claude podle zkráceného `SKILL.md` opravdu otevře `instalace.md` při zakládání projektu (chce zkoušku v živé session).

### Krok 6 přebírání sarsonj/rodokmen-skill: README, kontrola, zapis, overit, portaly (2026-11-11)

- **`kontrola.py`** (sloučeno ručně, tři střety): `--help`, čtení dat s BOM (`utf-8-sig`), nová upozornění (boční příbuzný bez textu, dokument bez popisu), chyby (alias `SAME` na zástupnou osobu, dva rody se stejným názvem). Naše `jen_dum` a import `podminky` zůstaly. Testy `tests/kontrola/*` 65/65 a 9/9.
- **`zapis.py`: jen podpříkaz `odkaz`** (přidá klíč zápisu do `r` u osoby nebo bočního příbuzného, zbytek `osoby.py` zůstane doslova, před zápisem se ověří, že se změnil jen ten seznam) a čtení vstupu v UTF-8. Naše `denik`, zámek a `--sloucit` zůstaly. Přibyly čtyři testy `TestOdkaz` v `tests/podminky/test_zapis.py` (upstream test nemá), 21 testů celkem. `SKILL.md` ho volá ve Fázi 2 (krok 6 zápisu), v pravidlech zápisu a v tabulce nástrojů.
- **`overit.py`: naše druhá nápověda smazána**, platí upstreamová na začátku souboru. Vedlejší důsledek: `overit.py <snímek> <výřez> --kontrast` bez prefixu (tři argumenty včetně přepínače) projde kontrolou počtu a spadne na rozbalení, místo aby vypsal nápovědu. Vědomě přijato.
- **`portaly.md`:** převzaty `zapis.py svazky` místo „ručně“, MZA (403 po 45–60 snímcích, vestavěný prohlížeč Claude desktop nepoužívat, 410 = vypršel token), pozemkové knihy Třeboň a Opava, pauza 5 s a zákaz smyček na pozadí, oprava čtení barev indikační skici. **Nepřevzat ostrý výřez skici** (`fetch` ve stránce mimo brzdu): odkaz na `cuzk_archiv.py export`. Z věty o skice vypadlo „stahování je placené“: nešlo ověřit a odporovalo `cuzk_archiv.py`, který listy stahuje.
- **`README.md`:** Cloudflare jako výchozí zveřejnění (4 místa) a strom `reference/`. **Číslo verze zůstalo 0.9.0 až do kroku 7.**
- **Neověřeno:** `tests/web/test_overit.py` se nespouštěl (měnil se v kroku 3); tvrzení o MZA (403, pozemkové knihy Třeboň a Opava) jsou z upstreamu, neověřeno na živých archivech.

## Krok 7 přebírání upstreamu: ověření právních tvrzení (2026-11-13)

- **§ 25b zákona 301/2000 Sb. doložen** čtením textu na zakonyprolidi.cz/cs/2000-301 (znění k 1. 1. 2025): zápis starší 100 / 75 / 30 let vydá úřad fyzické osobě, rodina je definována v § 8a odst. 6, mladší zápisy podle § 25 odst. 1. Převzato do `matriky.md` včetně rodiny a doslovného výpisu.
- **Chyba v upstreamu i v našem textu opravena:** do archivu jde kniha úmrtí po 75 letech od posledního zápisu (§ 23), ne po 30. „30“ je lhůta přístupu u úřadu (§ 25b). Opraveno v `matriky.md`, `SKILL.md`, `README.md`, `ged_import.py`. Upstream to dál tvrdí chybně.
- **„Lhůta běží u každého zápisu zvlášť“** zákon výslovně neříká; plyne z formulace „od provedení dotčeného zápisu“ (úsudek, ne citace).
- **Zahraniční lhůty (SK, AT, DE, PL, HU) neověřeny** primárními zdroji; v `metodika.md` označeno. Důvod: mimo hlavní oblast skillu, ověření pěti zákonů by bylo samostatná práce. Ověřit, až je někdo bude potřebovat.
- Tvrzení o MZA a pozemkových knihách Třeboně a Opavy v `portaly.md` zůstávají z upstreamu neověřená.

## Přebírání vzoha/dejiny-domu-skill 32bef07 → 5c1715b (2026-11-13)

- **Co se převzalo:** `reference/prameny.md` (sekce *Čísla domů*, indikační skica „N° X“, Heimatbücher, Brno, elipsa na všech mapách, farní hranice Gundackera), nové `tools/heimatbuch.py` (katalog DNB) a `tools/brno_encyklopedie.py` s testy `tests/podminky/test_heimatbuch.py` (3) a `test_brno_encyklopedie.py` (2), 11 portálů v `podminky.json` a řádky v `podminky.md`, kontroly v `zdravi.py`, sekce v `portaly.md` (Encyklopedie měst, Místní fotoarchivy, Slavné vily, Heimatbücher, Bundesarchiv, ÖNB/Polona/SBC), `utf-8-sig` ve čtení `domy.py` (`domy_web.py`), v `podminky.py` a `export_web.py`, komentář o přečíslování v šabloně `domy.py`. `ramecek.py` (`utf-8-sig`) už převzatý byl. Hlavičky „Původ“ jsou zvednuté jen u těchto souborů.
- **Úprava při převzetí:** `slusne.py` se u nás zapíná importem, proto `import slusne` bez volání `slusne.instaluj()` (u nás neexistuje). Řádky zdravi u `ddb`, `seidel` a dalších nástrojů, které tu nejsou, se nepřevzaly.
- **Ověření tvrzení v `prameny.md` (webové vyhledávání, jen přečtená shrnutí zdrojů, ne text zákonů):** doloženo vyhl. 97/1961 § 8, § 31 zákona o obcích (čísla nelze užívat opakovaně), zákon 266/1920 (podle návrhu z 1920), patent z 23. 3. 1857 č. 67 jako sčítací (ČSÚ), první vlna přečíslování 1805–1815; jen částečně patenty 10. 3. 1770 (zdroje se liší: únor × 10. březen) a 25. 10. 1804, sčítání 1869; neověřeno datum 1. 7. 2010 a novela 227/2009, „dodnes Brno“, příklady měst a let. Označeno poznámkou v sekci *Čísla domů*; doplnit z textu zákonů (zakonyprolidi.cz), až půjde o jejich citaci.
- **Nepřevzato:** `sdileni.py` a `sdileni.md` v původní podobě (580 řádků, posílá PR do cizích repozitářů); rozhodnutí 13. 11. 2026 je níže, kus se převzal jako jen čtení. Dál nepřevzato: `brno_scitani.py`, `ddb.py`, `europeana.py` a další nástroje, které v `rodokmen` nejsou (už dřív rozhodnuto: jen to, co dává smysl pro náš rozsah).
- **Živě ověřeno 13. 11. 2026 (jeden dotaz):** `heimatbuch.py Bleiswedel` (1 nález, kniha z 1966) a `brno_encyklopedie.py Poděbradova 5` (dům Orlovna, deska, 4 události). Ostatní kontroly `zdravi.py` nebyly spuštěny.

### `sdileni.py`: přebráno jen čtení (2026-11-13)

- **Rozhodnutí uživatele:** z `sdileni.py` a `sdileni.md` upstreamu `dejiny-domu-skill` přebrat **jen čtení** (`najdi`, `kniha`). Doporučoval jsem nepřebírat nic.
- **Co se převzalo:** `shared/tools/sdileni.py` (jen dotazy do Mapy matrik `ondrnovy.github.io/mapa-matrik` a indexu `pe-pan.github.io/matriky-index`, odhad snímku, poznámky ke knize, přečtené zápisy; brzda přes `slusne.pockej`, mezipaměť na den v `~/.cache/rodokmen_sdileni/`), `shared/reference/sdileni.md` (zúžený návod), řádek v tabulce nástrojů ve `SKILL.md`, sekce v `portaly.md`, dva portály v `podminky.json` a `podminky.md` (`vyrez: ne`), `tests/podminky/test_sdileni.py` (5 testů bez sítě).
- **Co se vědomě nepřevzalo a proč:** příkazy `bod`, `prehled`, `souhlas`, `kanal`, `navrh`, `odeslat`, fronta bodů a `data/sdileni.json`. Posílaly by údaje o bádání uživatele (kde bádá, které knihy, přepisy jmen) na cizí servery a do cizích repozitářů přes pull request nebo přes sběrnou schránku, kterou provozuje třetí strana (`mapa-matrik-schranka.schranka.workers.dev`). To je v rozporu se zásadou soukromí skillu (`soukromi.md`). Test `test_nic_se_neodesila` hlídá, že tyto funkce ani `subprocess` ve zdroji nejsou.
- **Proč čtení stačí:** ušetří listování knihou a nic neodchází. Rizika jsou jiná: závislost na dvou cizích službách bez záruky provozu (nástroj při výpadku řekne chybu a postup jde dál) a kvalita indexu (většinu přečetl jazykový model, proto je zápis vodítko, ne doklad a do dat jde jen to, co uživatel přečte sám).
- **Vrátit se k odesílání:** jen na výslovný pokyn a s rozborem soukromí; původní kód je v upstreamu (`skills/dejiny-domu/tools/sdileni.py`, commit 5c1715b).
- **Živě ověřeno 13. 11. 2026 (jeden dotaz):** `sdileni.py najdi Kozlany 1905 Z` vrátil knihu Kožlany 22, poznámky ke stránkování a 2 přečtené zápisy v indexu. První běh spadl na přerušeném čtení `knihy.json` (`IncompleteRead`), opraveno a pokryto testem. **Neověřeno:** příkaz `kniha` naživo; licence indexu CC BY 4.0 je podle návodu upstreamu, na stránce indexu jsem ji nekontroloval; tvar JSON mapy (`obce/<slug>.json`, `svazky/…`) je převzatý z upstreamového kódu.

### Dávkové stahování s frontou: zahozeno (2026-11-13)

- **Rozhodnutí uživatele:** nedělat. Byla to položka C z poznámek uživatele (fronta svazků, rozpočet MB, přeskakování hotového, zastavení při 429/503, časový limit na snímek).
- **Proč:** strojové stahování z ARON a eBadatelny může být blokované (poznámka 2026-11-05, neověřeno) a nástroj by musel zachovat brzdu, takže by přinesl málo; ruční stahování zůstává výchozí a `zarad.py` zařadí ručně stažené snímky. Část potřeby už kryje `aron_img.py … rozsah` (stáhne jen část svazku a přeskočí hotové).
- **Vrátit se k tomu:** jen na nový pokyn; zadání je v poznámkách `poznamky_pro_skill.md` v uživatelově projektu (2026-10-28 a 2026-11-03).

### `texty.md` a `zdravi.py` i ve skillu `rodokmen` (2026-11-13)
- **Rozhodnutí:** `skills/rodokmen/SKILL.md` odkazuje na `reference/texty.md` (před psaním textů pro web, ve Fázi 3) a má v tabulce nástrojů řádek `zdravi.py`. Soubory se nekopírují, jsou ve `shared/` a sdílí je oba skilly.
- **Proč:** po přesunu do `shared/` šlo jen o zmínku. Pravidla psaní (krátké věty, bez archivního žargonu, nejistota lidsky) platí pro příběh rodu stejně jako pro dům; `zdravi.py` pomáhá poznat, že portál změnil adresu nebo API.
- **Nezměněno:** `texty.md` zůstává beze změny obsahu, příklady z domů v něm zůstávají.

## Poznámky z uživatelova projektu 2026-11-22: co se zapracovalo a co ne (2026-11-23)

Deset poznámek z aktualizace 0.8.0 → 0.9.1 v sandboxu (macOS). Větev `fix/poznamky-2026-11-22`.

- **Zapracováno:** `npm install --cache "$TMPDIR/npm-cache"` a host `registry.npmjs.org` v `web.md` a `instalace.md`; `verze.py` vypisuje cestu instalace skillu, kterou porovnává (plugin z registru × složka skillu, výstup se lišil podle místa spuštění); `sdileni.py` rozliší výpadek (síť, nepovolený host) od „obec v mapě není“ a řekne, které hosty povolit; věta o číslu deníku (psát až po zápisu řádku) v `data.md`; tvar adresy pro `mista.py ruian` a host `ags.cuzk.cz` v hlavičce `mista.py`; ruční kopie `domy.py` do existujícího projektu v `skills/dum/SKILL.md`.
- **Už ve skillu a netřeba měnit:** zsh nerozděluje proměnnou na slova (`matriky.md`, technické pasti); písmo pro `mapa_knihy.py` (funkce `pismo()` hledá Arial v `/System/Library/Fonts/Supplemental`); cesta k verzi skillu (`SHARED_DIR/VERZE`, ne `SKILL_DIR/VERZE`; ověřeno grepem, v návodech jiná cesta není); mezipaměť `sdileni.py` mimo zapisovatelné složky (jede bez ní, commit `a3800ce`).
- **Dokončeno 2026-11-23 (kód):** `kontrola.py` varuje, když `data/STAV.md`, `todo.md` nebo `docs/todo.md` projektu zmiňují `něco.py`, které není v `tools/` ani `data/` (jen upozornění, test v `tests/kontrola/test_domy.py`). `mista.py` přijme celou adresu z výpisu `ruian` („Lhota 14, 12399 Lhota u Dubé“) i samotné PSČ za čárkou, takže `okoli` a `parcely` jdou zavolat s tím, co vypsal `ruian`; při nenalezení s obcí za čárkou vypíše, co k adrese zná jinde (testy v `tests/podminky/test_mista.py`). **Zúžení podle k. ú. nedělám:** k. ú. není v adrese, vyžadovalo by dotaz na parcelu každého kandidáta; PSČ stačí. **Číslo řádku** z výpisu nepřijímám (nástroj nemá stav mezi voláními); funguje celá adresa nebo `lat,lon`. **Seznam obcí v Mapě matrik** nástroj mít nemůže, dokud ho nevystaví mapa (`v1/obce/index.json` je 404).

## Poznámky z uživatelova projektu 2026-11-23: šest mapových poznámek (2026-11-23)

Šest poznámek z práce s mapami domu (`cuzk_archiv.py`, `geolab.py`). Stejná větev `fix/poznamky-2026-11-22`.

- **Zapracováno v kódu:** `cuzk_archiv.py prehled` a `adresy` předávají ImageMagicku písmo z `mapa_knihy.PISMO` (dřív padaly na „unable to read font“; `mapa_knihy.py` ho měl vyřešené, `cuzk_archiv.py` ne – proto dřívější „už ve skillu“ platilo jen pro `mapa_knihy.py`); bez písma `prehled` listy nepopíše, vypíše jejich pořadí a nepadne. `cuzk_archiv.export` při odpovědi „image exceeds the size limit“ sníží šířku na 70 % a zkusí znovu (do 500 px). `cuzk_archiv.get` a `geolab.stahni` zopakují i useknutý přenos (`IncompleteRead` je `HTTPException`, ne `OSError`, proto ho původní opakování nechytalo) a po vyčerpání pokusů skončí větou s hostem, ne tracebackem. Testy: `tests/podminky/test_cuzk_archiv.py`, `test_geolab.py`.
- **Zapracováno v návodech:** hosty pro sandbox (`ags.cuzk.gov.cz`, `ags.cuzk.cz`, `gis.cenia.cz`, `geolab.cz`, `oldmaps.geolab.cz`) v hlavičkách nástrojů a v `prameny.md`; indikační skica jako klíč k ztotožnění čp. se stavební parcelou a vrstva `pk` jako první pokus u malých obcí (`prameny.md`); postup, jak mapu zapsat jako zápis, aby ji `kontrola.py` přijala jako doklad (`prameny.md`, před odrážkou o zveřejnění map).
- **Zvolená cesta k mapě jako dokladu:** návod, ne změna `kontrola.py`. Zápis s `druh` `J` už dnes projde, má výřez, rámeček a přepis jako každý jiný zápis, takže se nic nového nevyvíjí. **Zavržená varianta:** nechat `kontrola.py` přijmout odkaz na `mapy.json` – ten je jen pro prolínání na webu, nemá `shrnuti` ani přepis a doklad bez čitelného textu by kontrolu oslabil.
- **Neověřeno:** živě proti serveru ČÚZK a Geolabu (testy jsou s napodobenými odpověďmi); sestavení `montage` s písmem jen na ukázkových obrázcích.

## Export do GEDCOM: `ged_export.py` (2026-11-22)
- **Rozhodnutí uživatele:** GEDCOM 5.5.1 jako výchozí (MacFamilyTree 11 umí i 7.0, ale vendor v manuálu 5.5.1 doporučuje, 7.0 podporuje málo programů), zdroje jako plnohodnotné `SOUR`, obrázky v první verzi ne.
- **Proč GEDCOM:** manuál MacFamilyTree 11.1 (kap. 1.5.2, 25) popisuje jako importní cestu jen GEDCOM (*Import GEDCOM file* na úvodní obrazovce, u médií se aplikace ptá na složku). Jiný importní formát vendor neuvádí.
- **Zdroje u osoby, ne u události:** zápis ze `zaznamy.json` cituje víc osob a víc událostí (křest Jana dokládá i jeho rodiče), takže přiřazení k `BIRT`/`MARR`/`DEAT` podle druhu zápisu by vyrobilo nepravdivé citace. Zápis proto visí na osobě s `PAGE` (svazek, snímek).
- **Soukromí:** `ISSUES` a `HYPOTEZY` se nevyvážejí (jsou pro web, mohou mít citlivé věci); příčina úmrtí jen u osob narozených před více než 100 lety (zdravotní údaj, `soukromi.md`); `--bez-zivych` vynechá osoby bez úmrtí narozené před méně než 100 lety. Bez přepínače se žijící exportují, soubor je ale jen na disku.
- **Nevyřešeno:** zacházení MacFamilyTree 11 s vlastními tagy a s médii není v manuálu popsáno textem, jen screenshoty; export je zkoušený jen vlastním importem (`tests/ged_export`), ne v MacFamilyTree 11.
- **Výřezy zápisů v exportu (2026-11-22, na pokyn uživatele):** výstup je jedna složka `pracovni/gedcom/` s `rodokmen.ged` a `media/<klic>.jpg`; `OBJE` je samostatný záznam odkazovaný ze `SOUR` (jediný tvar platný v 5.5.1 i 7.0), `FILE` relativní `media/…`. Jen `vyrezy/` (zápis, který zdroj dokládá), ne celé stránky z `zdroje/` (68 MB u ukázkového projektu, nic navíc nedokládají). Kopírují se jen výřezy zdrojů exportovaných osob, takže `--bez-zivych` je nevynese. Zavržené: `GEDZIP` (ZIP navíc, MacFamilyTree 11 importuje složku bez něj), obrázky u osoby místo u zdroje (stejný důvod jako u citací). Ověřeno testem i importem v MacFamilyTree 11 (2026-11-23): obrázek je u zdroje (*Source Citations* → *Media*), v seznamu *Media* je všech 41; u osoby samotné ne. Odkaz přímo z osoby uživatel zamítl – nechat u zdroje.

## Verze 0.9.3 místo 0.9.2 (2026-11-23)
- **Rozhodnutí:** GEDCOM export, opravy z poznámek z 22. a 23. 11. a dokumentace jdou do jednoho vydání 0.9.3. Verze 0.9.2 v tomto forku nevyšla (tag nevznikl), její sekce v `CHANGELOG.md` je sloučená do 0.9.3.
- **Proč:** tag `v0.9.2` už existuje v upstreamu (`sarsonj/rodokmen-skill`, jiné vydání: kontrola verze, MZA přes Playwright), takže stejné číslo u nás by označovalo dvě různé věci. Upstream mezitím vydal i 0.10.0; převzetí je v `docs/todo.md`.

## Poznámky z uživatelova projektu 2026-11-23: čtyři poznámky o knihách a pomocnících (2026-11-23)

Větev `fix/poznamky-2026-11-23-dalsi`, bez změny verze (vydání zvlášť).

- **Seznam knih ke stažení: `data/ke_stazeni.md` v šabloně projektu.** Jeden soubor s tabulkou (stav, kniha, roky, snímky, proč, odkaz na matriku, ZIP z pomůcky), ostatní místa na něj jen odkazují. `zarad.py … --proved` po úspěšném zařazení odškrtne řádek (`[ ]` → `[x] zařazeno <klíč>`); řádek najde podle čísla knihy v odkazu na matriku (`matrikaId/<id>` s hranicí čísla, `archivalieId/<id>`, `apu/<apu8>`), jiný nedotkne. **Soubor v projektu chybí → nástroj mlčí a nic nezakládá** (starší projekty ho nemají; aktualizace projektu mění jen `tools/` a `web/`, ne `data/`, a návod říká, že ho má Claude zkopírovat ze šablony). **Zavržené:** odškrtávat podle názvu knihy (nespolehlivé), zakládat soubor automaticky v `zarad.py` (zásah do projektu bez vyžádání).
- **Model pomocníka:** čtení kurentu před ~1830 zadávat Opusu, ne Sonnetu (`SKILL.md`, README). Opírá se o jednu knihu oddaných z přelomu 18./19. stol.: Sonnet přehlédl zápisy a „Panna“ přečetl jako „Anna“, Opus tutéž knihu přečetl spolehlivě. Pro kurent po roce 1830 zkušenost chybí a návod to říká. Zavržené: pravidlo „kurent vždy Opus“ bez data (nepodložené).
- **Sonnet „čte z přehledu“:** v zadání chtít přečtené jméno **každého** ženicha a nevěsty ze zvětšení do `postup.md`; „nenalezeno“ od Sonneta platí jako „bez zásahu“. Starší věta „na špatně čitelné knihy (kurent 1. poloviny 19. století) pomocníky nepouštěj“ je zúžená na vybledlé snímky, protože s přesným zadáním na Opusu kurent funguje.
- **Rychlé hledání v oddílu knihy zemřelých:** už popsané mapa knihy a montáž sloupců (`matriky.md`, bod 3 a 4) se doplnilo o půlstrany, příklad (18 let jedné vsi ve třech obrázcích), past s posunem stránky a ořez pro knihu oddaných. **Kód se nemění:** `--vedle` se zarovnáním podle linek tabulky je nápad bez ověření, jde do `docs/todo.md`.

## Index knihy: `data/indexy/` a `indexy.py` (2026-11-24)

Uživatel rozhodl, že se index dělá (návrh z poznámky z jeho projektu 2026-11-23). Větev `fix/poznamky-2026-11-23-dalsi`.

- **Problém:** hledání jedné osoby přeskočí ostatní zápisy, u „domácích“ knih se vracíme k témuž svazku znovu (v jednom projektu kniha oddaných v 14 hledáních, narozených v 9, zemřelých v 8) a přečtené jméno se čte podruhé.
- **Rozhodnuto:** index jako TSV `data/indexy/<klíč svazku ze svazky.json>.tsv`, pevné sloupce (první verze `druh snimek strana kniha jmeno datum ves cp vazby poznamka jistota`; téhož dne nahrazeno komunitním formátem, viz níž), nástroj `tools/indexy.py` (`pridej`, `hledej`, `stav`). `hledej` u každého indexu říká, co pokrývá, aby odpověď „jinde nejsou“ měla váhu. Index je vodítko se stavem „index“, ne `doc`.
- **Umístění:** `data/indexy/`, ne složka knihy v `pracovni/` (je v `.gitignore`; snímky jdou stáhnout znovu, přečtený index ne) a klíč svazku přežije přejmenování složky nástrojem `zarad.py`. Na web nepatří: `export_web.py` ho nečte a test to hlídá. `kontrola.py` hlásí chybu, když klíč indexu není ve `svazky.json` nebo nesedí záhlaví, a upozornění na snímek za koncem svazku.
- **Zavržené:** vlastní formát shodný s komunitním `precteno.tsv` (nezávislý cizí projekt bez záruky, hlavičky jsme nezkoumali; převod jde doplnit později), index do složky knihy v `pracovni/` (ztratil by se s úklidem), zápis zásahu z indexu rovnou jako `doc` (index čte model, často z vybledlého písma).
- **Nedokončeno:** nástroj zatím nic neindexuje sám, řádky připravuje pomocník (u kurentu před ~1830 Opus) a zapisuje hlavní session; šablona zakládá jen `data/indexy/README.md`. Starší projekty složku nemají: `indexy.py pridej` ji založí sám. Úspornost průchodu celou knihou jsme změřili jen na pilotu (rejstřík zemřelých farnosti, 1 snímek, 42 řádků, ~10 tis. tokenů kontextu, asi 1 % 5h limitu); průchod celou knihou ověřen nebyl.

### Index knihy: komunitní formát a odesílání přes schránku (2026-11-24)

- **Formát přepsán na komunitní** (`pe-pan/matriky-index`, `precteno.tsv`, ověřeno na ukázkové knize AHMP): `snimek datum typ obec osoby ostatni jistota cetl odkaz` plus naše `strana` a `kniha` (rejstříky, typ `I`). Důvod: shodné sloupce znamenají, že soubory jdou číst i porovnávat s komunitním indexem bez převodu. Jistota je slovně `vysoká | střední | nízká` (v ukázkové knize jen `nízká` a `střední`; „vysoká“ jsem v datech neviděl, vychází z návodu), nejisté kusy textu mají `[?]`. `jmeno` a `vazby` se sloučily do `osoby` („role: jméno; …“), `ves` a `cp` do `obec`. Klíč zůstává klíč svazku ze `svazky.json`, umístění `data/indexy/<klíč>.tsv`; komunitní `knihy.json` (katalog 1144 knih s počty přečtených zápisů a metadaty z `kniha.yaml`) nepřebíráme, souhrn počítá `indexy.py stav`.
- **Odesílání: uživatel rozhodl převzít, kanál „export + schránka“** (výslovný pokyn 2026-11-24; rozhodnutí z 2026-11-13 „jen čtení“ se tím mění, viz *`sdileni.py`: přebráno jen čtení*; tam uvedená podmínka „rozbor soukromí“ je splněna níž). Nástroj `shared/tools/prispevek.py`: `navrh` (nic neodchází, ukáže dávku a otisk), `souhlas ano [jméno] | ne`, `odeslat <otisk>`. `sdileni.py` zůstává jen čtecí a jeho test `test_nic_se_neodesila` platí dál.
- **Rozbor soukromí.** Ven jde jen doslovný přepis zápisů N, O, Z z podporovaných archivů (Porta fontium, eBadatelna SOA Praha, AHMP) starších zákonných lhůt (rok < letos − 100 u N, − 75 u O a Z; přísněji než minimum), s `cetl` ve tvaru model/effort datum; rejstříky, mladší řádky, řádky bez data a řádky se slovy o příbuzenství či ztotožnění se vynechají. Příspěvek jde přes **cizí službu** (sběrná schránka Mapy matrik, Cloudflare Worker autora Mapy matrik, `mapa-matrik-schranka.schranka.workers.dev`), která založí pull request do veřejného repozitáře (CC BY 4.0): nevratné, bez záruky provozu. Anonymně: v `cetl` jen model a datum; přispěvatele rozlišuje pseudonym, který schránka spočítá z náhodného klíče (`pracovni/sdileni/klic.txt`, mimo git). Jméno jen s výslovným souhlasem. Bez souhlasu (`data/sdileni.json`) a bez shody otisku dávky s tím, co uživatel viděl, se neodešle nic. Odesláno se zapisuje (otisk řádku) a podruhé se neposílá. Schránka dedupuje a limituje (200 řádků, 15 knih, 256 kB najednou).
- **Zavržené:** odesílání pod účtem GitHub přes `gh` (zveřejnilo by tvoje jméno a e-mail z commitu a umožnilo fork pod cizím repozitářem; chceš-li, zvážíme později), odesílání orientačních bodů do Mapy matrik (jiný projekt, zatím nepotřebné), `subprocess` a `git` v nástroji (schránka stačí jedním POST).
- **Neověřeno:** **živé odeslání se nezkoušelo** (nic naostro se neposílalo, test používá atrapu). Tvar těla příspěvku a limity jsou z README schránky (`ondrnovy/mapa-matrik`, `schranka/README.md`) a z upstreamového `sdileni.py` (5c1715b); jestli schránka přijme naše `cetl` s příponou „(z rodokmenu)“ a pole `nastroj` `rodokmen/prispevek.py`, uvidíme až při prvním odeslání. První odeslání dělej malé (pár řádků) a výsledek pull requestu zkontroluj.

### Index knihy: první zkouška na živém projektu (2026-11-24)

Druhá session s `claude --plugin-dir <worktree>` (0.9.5) v uživatelově projektu, zadání „najdi úmrtí <předka> v <obci>, asi 1870“ (kniha zemřelých farnosti).
- **Co se ukázalo.** Session šla nejdřív do přepsaného rejstříku zemřelých farnosti (1836–1882), ne do knihy: hledaný zemřel roku 1863, rejstřík uváděl stranu 4. Podle toho otevřela snímek 6, zápis byl na **snímku 7**; ověřila ho ve zvětšení a uložila šesti kroky (zápis, výřez, rámeček, přepis s překladem, stopa mezi příbuznými, deník č. 228; kontrola dat bez chyb). Index tedy posloužil jako vodítko a chybu o jeden snímek zachytilo ověření v knize. Číslo strany nevede na snímek přímo; pomůcku „zkus i sousední snímek“ jsme do návodu nedopsali.
- **Cena.** `/usage` za celou session: **1,55 USD** (Opus 5.5 1,55 USD, Haiku 0,0003 USD), 2 min 16 s API, 6 min 20 s celkem, 96 % vstupu z cache. Zahrnuje i uložení zápisu, ne jen hledání.
- **Výsledek hledání.** Jediný nositel hledaného jména v rejstříku je šestiměsíční chlapec, ne dospělý kolem roku 1870; zadání „asi 1870“ je tedy nejspíš chybné, původ údaje se ověřuje u uživatele.
- **Index (`indexy.py`) se nepoužil.** Projekt měl `.skill_verze` 0.9.1, `tools/indexy.py` a `data/indexy/` v něm nebyly (zjištěno 2026-11-24), takže session četla z pluginu 0.9.5 jen návody; rejstřík, podle kterého hledala, byl starší přepis. Zkouška platí jako hledání přes rejstřík farnosti, ne jako zkouška nástroje.
- **Co se tím neověřilo.** `indexy.py` a průchod celou knihou pomocníkem na Opusu, počet řádků s `[?]` a přesnost čtení. Ostré odeslání `prispevek.py` se nezkoušelo. Session pracovala v projektu na hlavní větvi a nic nekomitovala.

## Poznámky z uživatelova projektu 2026-11-23: opravy `zarad.py` a `aron_img.py`, rejstřík farnosti (2026-11-24)

Větev `fix/poznamky-2026-11-23-dalsi`, bez změny verze (CHANGELOG, sekce „Nevydáno“).

- **`zarad.py`, ARON svazek bez obce ve `svazky.json`** („Sbírka matrik Východočeského kraje, sign.: 148 …“): shoda svazku se pozná podle klíče (apu) a signatury, která stojí v `obsah.txt`, ne podle názvu; složka se u ARON jmenuje podle prvního řádku `obsah.txt` („Lhota 148“). Jiná signatura ve `svazky.json` se dál hlásí jako rozpor. **Zavržené:** přepisovat `svazky.json` automaticky (zásah do dat bez vyžádání; uživatel to udělá přes `zapis.py --sloucit`).
- **`zarad.py`, počet snímků a popis archiválie:** `SCANS` zná „Snímky“; archiv = „Místo uložení – Archivní fond“, popis z „Popis archiválie“ (anglické popisky zůstávají jako záloha).
- **Staré strojové kopie:** nástroj je **nemaže**. Je-li v kopii jen `s*.jpg` a `stahovani.log` a počet snímků sedí, vypíše hotový `rm -r` pro uživatele; automatická kontrola oprávnění Claudovi `rm -r` velkých složek zamítá i tehdy, když to pravidlo projektu ukládá. Jiné soubory nebo nesedící počet = „nemazat“.
- **`aron_img.py`:** 8znakový klíč ze `svazky.json` se doplní na celé apu z pole `url`; dřív to hlásilo „Svazek v ARONu není (HTTP 404)“, což svádí k závěru, že svazek neexistuje.
- **Návod `matriky.md`:** nenajde-li se úmrtí starého člověka v jeho vsi, nejdřív rejstřík zemřelých celé farnosti (výměnkář zemřel u příbuzných v sousední vsi téže farnosti). Opírá se o jeden případ; rejstřík se může splést v měsíci, platí matrika.
- **Model pomocníka u kurentu před ~1830 (Opus):** už byl v `SKILL.md` z 0.9.4, nic se nepřidávalo.


## Vydání 0.9.5: zkouška indexu, opravy před vydáním, návody a fork (2026-11-24)

Zkouška 0.9.5 na uživatelově projektu a vydání (PR #10, tag a vydání `v0.9.5`); následně PR #13 (návody, autor).

- **Zkouška se napoprvé neměla z čeho opřít.** Samotné `claude` v projektu načte plugin 0.9.4 z cache (`--plugin-dir <worktree>` je nutné pro nevydanou verzi), a projekt na 0.9.4 `tools/indexy.py` nemá. Po `novy_projekt.py` z worktree nástroj v projektu byl, `data/indexy/` zůstal prázdný (aktualizace do `data/` nic nepřevádí). Pilotní ruční přepis rejstříku 3823 (písmeno F) převedl skill sám přes `indexy.py pridej` (44 řádků, převodní skript `pracovni/index_3823/prevod_F.py` v projektu). **Zda skill sáhne po `indexy.py hledej` dřív než po knize, zůstává neověřeno** (viz `todo.md`).
- **Nalezené chyby, opraveno ještě v 0.9.5:**
  - `indexy.py hledej` nenašel přechýlené příjmení („Fiala“ × „Fialová“, rejstřík má ženy jako -ová). Opraveno porovnáním kmene bez koncovky. **Zavržené:** jen poradit „hledej kmen“ (záplata na straně uživatele).
  - `pridej` nekontroloval `cetl` ze vstupu; skill zapsal volný text a `prispevek.py` by řádky vyřadil. Nyní se odmítne vše mimo „model/effort RRRR-MM-DD“. Skill si navíc do `cetl` domyslel model (`claude-opus`); správně bylo `claude-opus-5-5/medium` (uživatel to věděl), uživatel opravil 44 řádků v projektu jedním `awk`. **Pravidlo:** model a effort se nehádají, neznámé zůstane prázdné a jde přes `--cetl`.
  - `kontrola.py` hlásil zmínky nástrojů z historie `todo.md`/`STAV.md` a `novy_projekt.py` (ten je jen ve skillu). Nyní se přeskočí řádky s „odstraněn/zrušen/nahrazen/nahradil/smazán“, přeškrtnutý text a `novy_projekt.py`; zbytek jde umlčet seznamem `nastroje_historie` v `data/web.json`. **Zavržené:** upravovat texty v uživatelově `todo.md` (jeho historie).
  - `novy_projekt.py` jen **upozorní** na `ke_stazeni.md` v kořeni vedle nového `data/ke_stazeni.md`; **neprovádí** přesun (zásah do dat bez vyžádání).
- **Návody:** `docs/vydani.md` (vydání) a `docs/aktualizace.md` (plugin a projekt); `CLAUDE.md` jen odkazuje (jedno místo pravdy). V návodu k vydání jsou pasti ze zkoušky: `gh` a `git push` v sandboxu jdou mimo něj, text PR do scratchpadu (ne `$TMPDIR`), zrušený `gh pr merge` mohl proběhnout (ověřit stav před opakováním).
- **Fork:** `plugin.json` a `marketplace.json` mají autora „Vaclav Miller“ a v popisu větu o forku (rozhodl uživatel). `LICENSE` zůstává s copyrightem původního autora (MIT to vyžaduje); druhý řádek s uživatelovým copyrightem se nepřidal (viz `todo.md`).
- **Číslo verze se nezvedlo** u PR #13: aplikace ukáže nového autora a popis až po aktualizaci pluginu; cache se bez nového čísla nepřeinstaluje.

## Vydání 0.9.6: klíč shody v indexu, rejstřík pomocníky, „index před knihou“ (2026-11-24)

**Rozhodnuto 2026-11-24** na podnětech z uživatelova projektu (kurent 1784–1834, rejstřík zemřelých 1834–1894).

- **Klíč shody v `indexy.py pridej` má i `obec` a `strana`.** Bez nich se v rejstříku bez dat zahodili stejnojmenní lidé z různých vsí na jednom snímku (35 ze 602 řádků). **Zavržené:** připisovat ves do `osoby`, jak to udělal uživatel jako obejití (ztíží hledání podle jména a ves má vlastní sloupec).
- **Značku knihy `pridej` nekontroluje, jen po zápisu vypíše různé značky.** Tvar se mezi knihami liší („N 1850–1870“, „Z lit. L.P“), pevný vzor by odmítal platné zápisy. Hlídá to zadání pomocníkovi a výpis; sjednocení je ruční. **Zavržené:** pevný vzor značky v kódu; vrátit se k němu, až bude víc knih a ustálí se tvary.
- **Krok „index před knihou“ je v `SKILL.md` a `matriky.md` bez opakované zkoušky** (rozhodl uživatel; původně se měla zkouška zopakovat před zápisem). Ověření při příštím hledání v projektu s indexem je v `docs/todo.md`.
- **Čísla ceny pomocníků** (0,7 % / 1,25 % okna na snímek) jsou z jednoho projektu a plánu Team; v návodu jsou jako řád, ne slib.

## Poznámky z uživatelova projektu 2026-11-24 až 11-27: cena a kvalita indexu (2026-11-27)

Větev `claude/nove-podnety-zlepseni-bba235`, vydáno v 0.9.7 (do té doby CHANGELOG, sekce „Nevydáno“). Pořadí rozhodl uživatel: nejdřív drobnosti k indexu, potom zvlášť složka `knihy/` (viz `todo.md`).

- **`indexy.py pridej` kontroluje tvar `datum` a odmítne `kniha` ve tvaru samotného roku** („1832“, „1832[?]“). Pomocníci psali „1832[?]“ do `datum` a rok ročníku do `kniha` (78 řádků); uživatel to obcházel slučovacím skriptem. Tím se mění rozhodnutí z 0.9.6 jen částečně: **tvar značky knihy se dál nekontroluje**, odmítá se jen značka, která je zjevně rok. **Zavržené:** pevný vzor značky (důvod z 0.9.6 trvá); u `typ` kontrola „I místo O“ v kódu není, protože oddaní (`O`) jsou platný typ – drží to zadání pomocníka.
- **Cena indexu podle řádků na snímek, ne podle snímků**, a kalibrace první malou dávkou s hlídáním týdenního limitu. Čísla (0,9 / 1,06 / 1,2 / 1,6 / 2,6 % okna na snímek, 0,17 bodu týdne) jsou z jednoho projektu a plánu Team; v návodu jako řád.
- **Pilot u nepravidelného rejstříku** (76 % nízké jistoty na Opus/medium) a past „list N ve farnosti s víc knihami téhož typu“ jsou návod v `matriky.md`, bez nástroje.
- **Nepřevzato:** nástroj na pás prvního řádku (`mapa_knihy.py` už podobně dělá mapu záhlaví; stačí věta v návodu).


## Vydání 0.9.7 a dotažení 0.9.6 (2026-11-27)

- **0.9.6 se vydala na GitHubu dodatečně** (tag `v0.9.6` na merge `3ce0841` PR #14, 2026-11-27): PR byl přimergovaný 24. 11., ale kroky 8–10 z `docs/vydani.md` se neudělaly. Text vydání je sekce 0.9.6 z CHANGELOGu beze změny.
- **Bump Astra na 7.4.13 (`5887f2a`) vznikl na větvi `chore/release-0.9.6` až po mergi a do `main` nedošel;** do 0.9.7 se přebral cherry-pickem. Ověřeno: `novy_projekt.py --ukazka`, `npm install`, `npm run data`, `npm run build` rc=0 s Astro 7.4.13.
- **0.9.7 je oprava (zvedá se `Z`):** bezpečnostní bump šablony, kontrola `datum`/`kniha` v `indexy.py pridej` a návody k indexu. Složka `knihy/` se odkládá do další verze (migrace desítek GB, vlastní kolo; viz `todo.md`).
- **Vydáno 2026-11-27:** PR #15 přimergovaný (`285c888`), tag a vydání `v0.9.7` na tomto commitu. Hlavní checkout stáhl uživatel (`git pull`, `shared/VERZE` 0.9.7) a pustil `/reload-plugins` (plugin „re-read from its folder“). `~/.claude/plugins/installed_plugins.json` ale dál uvádí 0.9.6 – kontrola z `vydani.md` (*Ověření*) tím neprošla; viz `todo.md`.
- **Úklid větví 2026-11-27:** smazáno 17 sloučených lokálních větví (`git branch -d`) a 6 na `origin`; zbyl jen `main`. Položka úklidu v `todo.md` tím odpadla.

## Celé knihy do složky `knihy/`

**Rozhodnuto 2026-11-28** (body návrhu z `poznamky_pro_skill.md` uživatelova projektu, 2026-11-27, prošel uživatel jeden po druhém). Problém: v `pracovni/` je 35 GB, 116 celých knih (`*_manual`) smíchaných s výstupy pomocníků, výřezy a 629 volnými soubory; úklid `pracovni/` hrozí smazáním knihy, kterou je pak nutné stahovat znovu.

- **Umístění: `knihy/` v kořeni projektu, mimo git** (šablona `.gitignore`; existujícímu projektu ji doplní aktualizace, jinak by se knihy dostaly do gitu); názvy složek beze změny. Úprava `.claude/settings.json` z původního návrhu není potřeba: sandbox povoluje zápis do celé složky projektu a šablona žádné povolené zápisy pro `pracovni/` nemá (ověřeno 2026-11-28). **Zavržené:** `pracovni/knihy/` (úklid celé `pracovni/` by knihy smazal dál, problém by se vyřešil jen napůl); jedna sdílená složka mimo projekt (cesta mimo projekt do sandboxu a do konfigurace, kvůli úspoře místa jen u více projektů).
- **`zarad.py` hledá nezařazené složky v `knihy/` i v `pracovni/` a zařazenou knihu přesune do `knihy/`.** Návod nově říká stahovat ručně rovnou do `knihy/`; starý zvyk (`pracovni/`) dál funguje. **Zavržené:** jen `knihy/` (složku staženou postaru by nástroj neviděl).
- **Strojové stahování se nemění:** `aron_img.py rozsah` dál ukládá do `pracovni/aron_<apu>/`, mezipaměti `pracovni/.cache_*` zůstávají. Do `knihy/` se dostane jen to, co zařadí `zarad.py`. Rozhodl uživatel proti doporučení (výchozí `knihy/` by chránilo i stažené úseky, ale plnilo `knihy/` i krátkými úseky). Ostatní stahovací nástroje do složky knihy neukládají (ověřeno grepem 2026-11-28: `portafontium.py` a popisy svazků ARON jdou do mezipaměti).
- **Migrace automaticky při aktualizaci projektu (`novy_projekt.py`):** složky `pracovni/*_manual/` se přejmenují do `knihy/` (`os.rename`, nic se nekopíruje ani nemaže), nástroj vypíše přesunuté a místa v `data/` se starou cestou; jejich přepsání Claude nabídne, sám je nepřepisuje. Druhé spuštění nic nedělá; `pom_*`, `.cache_*`, volné soubory a složka, jejíž jméno už v `knihy/` existuje, zůstanou. **Zavržené:** jen vypsat příkazy `mv` (116 příkazů ručně); bez migrace (staré knihy by zůstaly ohrožené).
- **`kontrola.py` hlásí upozornění, ne chybu:** kniha `*_manual` ještě v `pracovni/` a svazek s `upload: manual` bez složky v `knihy/`. Snímky mohou být smazané vědomě (jdou stáhnout znovu), to není chyba dat. **Zavržené:** chyba (smazaná kniha by blokovala sestavení webu).
- **Vstupní JSONy pro `zapis.py` do `pracovni/_vstupy/`; `zapis.py` vstup z této složky po úspěšném zápisu smaže** (jinde nic nemaže, při chybě vstup nechá). Obsah je v `data/` a v gitu. **Zavržené:** mazání ručně po dávce; ponechat jak je (volné soubory dál přibývají).
- **Provedeno 2026-11-28** na větvi `feat/knihy-slozka` (CHANGELOG „Nevydáno“). Migrace přeskočí přesun, když `.gitignore` chybí nebo je odkaz; přesouvá jen skutečné složky `*_manual` (ne odkazy ani soubory). Testy: `test_aktualizace.py` případ 23, `test_zarad.py` (zařazení z obou míst), `tests/kontrola/test_knihy.py`, `test_zapis.py` (mazání jen v `_vstupy/`, při chybě vstup zůstane).

## Drobnosti z poznámek uživatele: stejnojmenné obce, `--typ` a řádky `I`, sousední snímky (2026-11-28)

- **`pomucka.py hledej` seskupí výsledky podle místa.** Problém: `hledej "<obec>"` vypsal v pořadí pomůcky nejdřív stejnojmennou obec z cizí farnosti a hledaná byla níž pod svou farou. Okres se bere z „matričního místa“ (`Obec (Okres, Česko)`, u části obce `Část (Obec, Okres, Česko : …)`); skupina = místo + nadřazená obec + okres, v záhlaví fary. Přesná shoda jména jde před částečnou („Lhota“ před „Horní Lhota“), kniha nalezená jen podle názvu fary má skupinu fary. Je-li skupin víc, výpis to řekne nahoře. **Zavržené:** jen přidat okres na řádek knihy (pořadí by dál vedlo k první, cizí knize); ptát se na okres argumentem (uživatel ho často nezná, výpis ho ukáže).
- **`indexy.py hledej --typ N|O|Z` řekne, kolik řádků rejstříku vyřadil**, místo aby je jen popsala nápověda: rejstřík zemřelých má typ `I`, takže `--typ Z` ho potichu skryl a „nenalezeno“ klamalo. Filtr se nemění (`--typ Z` dál znamená zápisy z knihy).
- **„Zkus i sousední snímky“ dopsáno do `matriky.md`** (krok 3 hledání), i když se opírá o jediný případ (strana 4 → snímek 7, odhad 6; viz „Index knihy: první zkouška…“): rada je levná a neškodí.

## Poznámky uživatele: eBadatelna, mapa rejstříku, genitiv (2026-11-28)

- **eBadatelna, „Register type“:** zapsáno do `portaly.md` podle jednoho případu (Žleby 16–19, SOA Praha); pravidlo „rozhoduje obecný popis“ je levné a chybu nezpůsobí. Litera ↔ „Original name“ dtto.
- **Mapa rejstříku:** starší rada v `matriky.md` (pás prvního řádku ukáže začátky písmen) se s novou zkušeností rozchází; ponechány obě zkušenosti v jedné odrážce a doplněno, co fungovalo spolehlivě, místo mazání staré rady.
- **`montage -label` bez písma:** poznámka uživatele ho doporučovala jako náhradu za `-annotate`, zkouška na ImageMagick 7.1.2 (macOS) ukázala, že bez `-font` padá stejně („unable to read font“, rc=1) a s `-font …/Arial.ttf` projde (rc=0). Návod proto dál chce `-font`; doporučení z poznámky nepřevzato.
- **Genitiv otec/matka:** do zadání pomocníků (jeden chybný řádek ze ~40 u Sonnetu).

## Rejstřík po písmenech podle potřeby, hlídání limitů (2026-11-28)

**Zadání uživatele:** před hledáním v knize nejdřív najít rejstřík (samostatný svazek nebo přímo v knize) a přepsat z něj jen písmeno hledaného příjmení (Novák → N, Svoboda až později → S). Šetří to cenu, nechává možnost přepsat rejstřík celý později a index slouží dalším hledáním, i když je to dál jen pomůcka. Hlídat pětihodinové okno i týdenní limit.

- **Nahrazuje pravidlo „rejstřík přepiš celý hned při prvním otevření“** (`matriky.md`, *Index knihy*). Celý rejstřík jen na přání uživatele (`prepsano <klíč> vse <od>-<do>`).
- **Evidence písmen v nástroji, ne jen pravidlem v textu** (rozhodl uživatel podle doporučení): `data/indexy/<klíč>.pismena.json`, příkazy `indexy.py mapa` a `prepsano`. Důvod: `hledej` dřív odvozoval pokrytí jen ze snímků a let, takže po přepsání N by „Svoboda nenalezen“ vypadalo průkazně. Nově u nepřepsaného písmene napíše „neshoda nic neznamená“ a kde písmeno je. **Zavržené:** zápis přepsaných písmen do deníku a `obsah.md` (nástroj by dál ukazoval zavádějící pokrytí). Svazek bez `.pismena.json` (starší index, rychlý průchod knihou) se chová jako dřív.
- **`prepsano` vyžaduje mapu písmene** (nejdřív zjistit, kde písmeno je) a upozorní na snímky písmene bez řádku `I`; nezastaví, protože prázdný snímek může být skutečně prázdný. Změna snímků písmene v `mapa` přepsání zruší.
- **Jiné tvary počátečního písmene** (V/W, Č/C/Cz/Tsch, Š/Ž/Sch, I/J/Y …) `hledej` jen připomene, jsou-li zmapované; výčet je vodítko, ne úplný.
- **Známé omezení:** `mapa` drží jeden rozsah snímků na písmeno. Roční rejstříky (písmeno roztroušené po knize) se řeší deníkem a označením písmene až po projití všech ročníků. Víc rozsahů na písmeno, až to bude potřeba. **Překonáno 2026-12-17**, viz „Poznámky z uživatelova projektu 2026-11-28 až 12-16“.
- **Limity:** výchozí stropy týden do ~98 %, pětihodinové okno neplánovat přes ~90 %, nedá-li uživatel jiné (stropy uživatel používá ve svém projektu). Claude stav limitů nevidí (`/usage` ukazuje čísla uživateli), proto se ptá před kolem a po první dávce, nemá-li nástroj. **Zavržené:** pevný strop na kolo bez ptaní (neví, kolik už je vyčerpáno).

## Vydání 0.9.9 (2026-11-28)

- **Číslo 0.9.9 zvolil uživatel.** Claude doporučoval 0.11.0 (nové funkce zvedají `Y`), ale ukázalo se, že upstream `sarsonj/rodokmen-skill` má tagy `v0.10.0` až `v0.11.1` (`git ls-remote --tags upstream`), takže by se 0.10.x i 0.11.x střetly; 0.9.8 se přeskočila. `docs/vydani.md` teď řadu upstreamových tagů uvádí a odkazuje na ověření.
- **Vydávalo se z větve s nevydanou prací, ne z `main`:** `chore/release-0.9.9` vznikla z `feat/rejstrik-po-pismenech` (nesla i `feat/knihy-slozka`), protože ty větve nebyly pushnuté. PR #16, merge `a9c244a`, tag a vydání `v0.9.9`.

## Vějíř s jiným předkem uprostřed (2026-11-28)

Uživatel se zeptal, jestli jde vějíř vygenerovat i pro jiné osoby než výchozí; po rozboru zvolil doporučenou variantu.

- **Jen předek výchozí osoby, volbou `fan_chart.py --stred N`.** Předci jsou v `data/osoby.py` číslovaní Kekulého čísly od osoby 1, takže větev předka N se jen přečísluje (předek k nad N dostane `(1 << g) | (k & ((1 << g) - 1))`). Zrcadlení (`SAME`) uvnitř větve zůstane, větev zrcadlená odjinud se zkopíruje.
- **Zavrženo:** vějíř pro manžela nebo jinou rodinu v témž projektu. Jejich předci v datech nejsou (`SIDE` má jen krátký popis bez předků) a víc rodokmenů v jednom projektu by byla velká změna datového modelu; pro jinou rodinu je samostatný projekt. Vějíř pro sourozence by byl totožný, jen s jiným jménem uprostřed – nedělá se.
- **Soubory `rodokmen_vejir_<N>.*`**, aby plakát předka nepřepsal hlavní plakát. Legenda rodů se u jiného středu vynechá (rody jsou osm pradědečků výchozí osoby a u jiného středu leží v jiném prstenci); počet zápisů v podtitulu zůstává za celý projekt.
- **Na webu výběr „Uprostřed“ pro rodiče a prarodiče (2–7)** (rozhodl uživatel: stačí on a dvě generace zpět). Vějíře předgeneruje `export_web.py` týmž `fan_chart.py --stred` do `web/public/vejir/<číslo>.svg` a stránka je načte až po výběru (jeden má gzip ~13 KB). Zavrženo kreslení vějíře v prohlížeči (JavaScript): kreslení by existovalo dvakrát a rozešlo by se. Brána přihlášení chrání `.svg` stejně jako zbytek webu.
- **Do `main` se to dostalo až 2026-12-16** (PR #22, merge `256854b`). Větev `feat/vejir-stred` nebyla pushnutá a poznámka o ní ležela jen v jejím vlastním `todo.md`, takže ji vydání 0.10.3 a 0.10.4 minula. Našla se přes `git branch --no-merged origin/main`; postup vydání to teď kontroluje (`docs/vydani.md`, *Pasti*).

## Přebírání `sarsonj/rodokmen-skill` 0.10.0 → 0.12.1, skupina 1: pravidla archivů (2026-12-05)

Větev `feat/upstream-archivy` (z `main`). Upstream `0fb0c03` → `57b6964`, 19 commitů, 51 souborů. Rozbor po commitech roztřídil změny do pěti skupin; uživatel zvolil začít skupinou 1 (pravidla archivů), protože jde o podmínky archivů a u AHMP o nefunkční nástroje. Ostatní skupiny čekají v `docs/todo.md`.

**Převzato** (`git merge-file`, základ `0fb0c03`; konflikty řešené ručně):
- **ZA Opava jen v Claude in Chrome.** `slusne.py` má `ZAKAZ["archives.cz"]` (robots.txt „Disallow: /“, obrázky skriptům 403/404, úvodní stránka zakazuje automatizované prohlížení); `soal_zoomify.py` Opavu odmítne s návodem. `podminky.json`: `digi.archives.cz` i `images.archives.cz` bez skriptů. Playwright tam od 11/2026 neprojde (Radware), vestavěný prohlížeč aplikace Claude už dřív ne.
- **AHMP: starý katalog skončil 30. 11. 2026.** 5. 12. 2026 ověřeno jedním dotazem přes brzdu: `katalog.ahmp.cz/pragapublica/` přesměruje na ověření nového katalogu `digi.ahmp.cz`. `ahmp_search.sh` a `ahmp_scan.py` končí hláškou (zůstávají pro případ obnovení), `ZAKAZ` pro `digi.ahmp.cz` a `digi-images.ahmp.cz`, nové položky v `podminky.json`. Návod (`portaly.md`, `SKILL.md`) je přepsaný do minulého času, upstream ho má ještě jako „do 30. 11.“.
- **`cache.py z-chromu`:** složí snímek ZA Opava nebo AHMP z dlaždic, které si prohlížeč snímků uložil do mezipaměti Chromu (Edge, Brave), bez dotazu na archiv; formáty „simple“ (macOS, Linux) i „blockfile“ (Windows). Upstream k tomu test nemá, přidán `tests/brzda/test_z_chromu.py` (falešná mezipaměť, bez sítě; ověří i ohlášení chybějící dlaždice).
- **Výklad podmínek archivu** (ZA Opava, AHMP, SOA Třeboň) z upstreamu: správce skillu je vykládá jako zákaz hromadného a automatického stahování, ne čtení jednotlivých snímků tempem člověka. Návod říká, že je to výklad, ne svolení archivu – Claude ho řekne uživateli a rozhodnutí nechá jemu, s jinou cestou (FamilySearch, čte uživatel sám).
- **Tempo v prohlížeči aspoň 10 s**, výslovným krokem čekání (`browser_batch` → `computer` `wait`, Playwright `browser_wait_for`); náhledy celé knihy jen výjimečně. Nahrazuje naše „5 s při cíleném hledání, 10 s při listování“.
- **MZA:** počítat jen s 10–15 snímky denně (limit na IP), tempo 15 s, po blokaci pauza aspoň den. **Po blokaci nikdy jiná síť, VPN ani mobilní data** – i obecně v `SKILL.md` (Šetrně k archivům).
- **SOA Praha:** omezení automatizovaného provozu i v prohlížeči (oznámení na úvodní stránce, 11/2026).
- **Hlídač sítě i pro WebFetch:** `hlidac_site.py` zamítne WebFetch na weby archivů (seznam + weby z `slusne.LIMITY` a `ZAKAZ`), jiné weby pustí; `novy_projekt.py` dává hook i na `WebFetch`. Projekty s hlídačem dostanou nový matcher až aktualizací projektu.
- **Slovensko:** církevní knihy ve státním archivu jsou přístupné po 90 letech od zápisu (zákon 395/2002 Z. z., § 13), 100 let platí pro státní matriky (`metodika.md`, `portaly.md`). **Neověřeno** proti znění zákona, převzato z upstreamu.
- Cestou ve stejných souborech: brzda nebere 403 u neveřejného díla Krameria jako blokaci; značka `-w` v `slusne.py curl` bez skutečného konce řádku (Windows); `soal_zoomify.py` u 404 nekouší znovu; úklid dočasných složek AHMP (#220); hlídač pozná i `python3.11`. Testy `test_brzda.py` a `test_curl.py` převzaty v upstreamové podobě (Opava je zakázaná, `test_curl` zkouší 429 na `digi.nacr.cz`).

- **Navíc u nás (upstream `zdravi.py` nemá):** `zdravi.py` už nekontroluje AHMP (`ahmp_search.sh`, `ahmp_scan.py`) ani obrázkový server ZA Opava – oba stojí podle `slusne.py`, kontrola by jen hlásila chybu; `mapa_knihy.py ahmp` v nápovědě říká, že jde jen o starý katalog.

**Nepřevzato v této skupině:** `novy_projekt.py` z upstreamu (vlastní ochranu proti symlinkům máme, převzat jen matcher hooku); odkazy na `mapa_knihy.py --sloupce`, `folio.py` a Node ≥ 22.12, které merge zatáhl do `matriky.md`, `instalace.md` a `SKILL.md` – patří do skupiny 2 a bez ní by návod odkazoval na neexistující přepínač; zbytek změn `SKILL.md` (GEDCOM a MyHeritage, Cloudflare jako výchozí, zkrácená tabulka nástrojů a pomocníci) – náš text je jiný a pozdější.

## Přebírání `sarsonj/rodokmen-skill` 0.10.0 → 0.12.1, skupina 2: nové funkce (2026-12-05)

Větev `feat/upstream-archivy`, hned po skupině 1. Uživatel zvolil skupinu 2 před opravou brzdy (`curl -L`) a ověřením skupiny 1, ty zůstávají v `docs/todo.md`. Postup stejný: `git merge-file` se základem `0fb0c03`, konflikty ručně, části patřící do jiných skupin vyřazené.

**Převzato:**
- **`mapa_knihy.py --sloupce`** (rejstřík po svislých pruzích v plném rozlišení, dlouhé pruhy na díly s překryvem, nejvýš 4 snímky) a pravidla v `matriky.md`: „v rejstříku není“ až po čtení po sloupcích, ozdobné Š („St“/„Sſt“), W/V/O, C/K/G. Totéž do zadání pomocníkům v `SKILL.md`. Test `tests/mapa/test_sloupce.py`.
- **`folio.py`** (folio/strana → snímek z několika dvojic) a věta v `matriky.md` u kroku „Index, pak rejstřík, pak kniha“ (náš krok s `indexy.py` zůstal). Test `tests/folio/test_folio.py`.
- **`kontrola.py`:** tvar faktů s čárkou (sňatek bez čárky mezi místem a partnerem, místo sňatku mimo `mista.json`, doplněk u `*`/`†` bez čárky), „příčina:“ mezi citlivými údaji, tvar `ISSUES` a `HYPOTEZY`, klíče v `prepisy.json`, chybějící výřez dokumentu. K tomu odolnost `export_web.py` proti špatnému tvaru `ISSUES`/`HYPOTEZY` (jinak by export spadl). Testy v `tests/kontrola/test_cisla.py`.
- **Tvar faktů v návodu** (`data.md`, hlavička `template/data/osoby.py`): `značka datum místo [čp. N], doplněk`, příčina úmrtí jako `příčina: …`. Hlášky a text upravené na náš `ged_export.py`: ten bere jako místo text před první čárkou, nic nehádá podle `mista.json` (to dělá až upstreamový export, skupina 4). Náš `parse_event` nově zahodí předponu „příčina:“, aby nešla do `CAUS` doslova.
- **Ukázkový projekt** (`template/ukazka/osoby.py`): 176 sňatků dostalo čárku před partnerem, jinak by kontrola v ukázce hlásila upozornění. Upstreamový soubor jsme nepřevzali (viz todo), oprava je mechanická, jen čárky.
- **`zapis.py` bez tichého přepsání:** náhrada položky, které chybí dosavadní pole, se odmítne beze změny souboru; `--prepsat` nahradí celou, s `--sloucit` nejde dohromady. Zapracováno do naší funkce `zapis()` (zámek, mazání vstupu z `pracovni/_vstupy/` – odmítnutý vstup se nemaže), ne převzetím upstreamového `main`. Testy v `tests/podminky/test_zapis.py` (dřívější test „bez --sloucit nahradí celou položku“ nahrazen odmítnutím a testem `--prepsat`).
- **Node ≥ 22.12** (Astro 7, které už máme): kontrola v `web/scripts/data.mjs`, `engines` v `package.json`, `instalace.md`, `SKILL.md`.

**Nepřevzato v této skupině:** vazba osob na původní strom (`ged`, `uid`, `zapis.py ged`, kontrola `ged` v `kontrola.py`, odstavec v `data.md`) – patří k upstreamovému `ged_import.py`/`ged_export.py --rozdil` (skupina 4); upstreamová kapitola Export do GEDCOM v `data.md` (náš export je jiný); `pripravit-apache` v `package.json` (skupina 4); `astro preview --ignore-lock` (neověřeno, skupina 3); v `SKILL.md` odstavec „Záporný výsledek pomocníka jen s dokladem“ (upstream 0.10.2) – nebyl v zadání skupiny, navržen uživateli zvlášť.

## Přebírání `sarsonj/rodokmen-skill` 0.10.0 → 0.12.1: export GEDCOM a MyHeritage (část skupiny 4)

**Rozhodnuto 2026-12-06** (uživatel): úpravy pro MyHeritage se převezmou přednostně, před zbytkem skupiny 3 a 4, a **základem exportu je upstreamový `ged_export.py`**, do kterého se doplní to, co měl jen náš export pro MacFamilyTree. Větev `feat/upstream-archivy`.

**Varianty.** (a) Upstreamový export jako základ + naše funkce pro MacFamilyTree – zvoleno: upstream je odzkoušený importem do Family Tree Builderu a MyHeritage (zkoušky T12/T15 v upstreamu), žijící ve výchozím stavu skrývá a další přebírání nebude ruční. (b) Doplnit funkce do našeho exportu (437 řádků) – zavrženo: přenášelo by se po kouscích asi 900 řádků a každé další přebírání by bylo ruční. Riziko (a): výstup po změně není ověřený v MacFamilyTree 11.

**Převzato:**
- `shared/tools/ged_export.py` celý z upstreamu (57b6964): ZIP s `media/`, `--slozka` pro Family Tree Builder (absolutní cesty, BOM, CRLF, osobní fotky), `--cp-v-miste`, `--koren`, `--rozdil` a `--se-zmenenymi` (sloučení se stromem na MyHeritage), ochrana žijících a zemřelých do 30 let (`--zijici` jen na výslovné přání), pravidla 0.12.1 (místo sňatku podle `mista.json` bez hádání, příčina úmrtí jen z „příčina:“, data s „(?)“ a měsíci slovy).
- `ged_import.py` sloučený `git merge-file` bez konfliktu: `--osoby` píše `ged`/`uid`, `--ged-id [--zapsat]`, do faktů jen obec.
- `zapis.py ged` (funkce `nastav()` doslova z upstreamu), kontrola vazby `ged` v `kontrola.py`; `kontrola.py` k tomu dostal třetí druh výstupu `informace:` (upstream ho má, u nás chyběl – bez něj kontrola padala na `NameError`).
- Hlášky `kontrola.py` o tvaru faktů vrácené na upstreamové znění (export teď místo hledá v `mista.json`), s naším doplňkem o mapě webu.
- Návody: kapitola Export do GEDCOM a Sloučení se stromem na MyHeritage v `data.md`, pole `ged`/`uid`, vazba na strom v importu; v `SKILL.md` nabídka exportu (MyHeritage, Ancestry, Geni, test DNA) a otázka na žijící před exportem; odkaz v `soukromi.md`; README.
- Testy `tests/gedcom/test_ged_export.py` (166) a `test_ged_vazba.py` (33) s cestou `shared/tools`. Ukázka: osoba 64 má „příčina: cholera“ (jako upstream; test to čeká).

**Doplněno pro MacFamilyTree:** `--verze 7` (GEDCOM 7.0) jako převod hotového 5.5.1 funkcí `to_v7()`: hlavička (VERS 7.0, bez CHAR a GEDC.FORM, LANG cs), CONC spojené, FORM jako MIME, vložené `OBJE` na samostatné záznamy (stejný obrázek jednou), fráze data jako `PHRASE`, `RESN` velkými písmeny, úvodní „@“ zdvojené, tagy `_…` vynechané. Převod místo úprav uvnitř exportu, aby upstreamový kód zůstal beze změn a další přebírání šlo mechanicky. `--verze 7` nejde se `--slozka` a `--rozdil` (FTB a MyHeritage berou 5.5.1). Test `tests/gedcom/test_ged_v7.py` (21). Návod k MacFamilyTree v `data.md` u exportu.

**Odstraněno z našeho exportu (2026-11-22) a čím se to nahrazuje:**
- `--bez-zivych` (žijící se vyvážely ve výchozím stavu) → upstream žijící a zemřelé do 30 let ve výchozím stavu skryje, údaje jen s `--zijici`.
- Výstup do složky `pracovni/gedcom/` → `pracovni/rodokmen.zip` (nebo `--slozka`, `--bez-obrazku`).
- Citace zápisu jen u osoby (rozhodnutí 2026-11-22, „Zdroje u osoby, ne u události“) → upstream cituje u události, když sedí druh i rok zápisu, jinak u osoby; zdrojem je svazek (se `--slozka` zápis). Upstream tím řeší i důvod našeho rozhodnutí (křest syna v `r` otce není otcovo narození).
- `tests/ged_export/` → `tests/gedcom/`.

**Neověřeno:** import do Family Tree Builderu, na web MyHeritage a do MacFamilyTree 11 (soubory ověřené jen zpětným načtením `ged_import.read()` a testy); GEDCOM 7.0 žádným validátorem.

## Přebírání `sarsonj/rodokmen-skill` 0.10.0 → 0.12.1: pravidlo o záporném výsledku, brzda u `curl -L`, skupina 3

**Rozhodnuto 2026-12-06** (uživatel: „udělej 1, 2, 3“). Větev `feat/upstream-archivy`.

**Záporný výsledek pomocníka jen s dokladem** (upstream 0.10.2, `SKILL.md`). Převzato do odstavce o pomocnících, ale jen to, co u nás chybělo: navazující úseky se překrývají o snímek, do zadání struktura pramene, v deníku úsek „s dokladem“ a „orientačně“ („znovu nehledat“ jen pro první), hledání naslepo silnějšímu modelu. Řádek do `postup.md` u každého snímku a čtení ze zvětšení už v odstavci „Jak zadání psát“ byly – nové pravidlo na ně odkazuje, nekopíruje je. Důvod převzetí: stejná třída chyby jako „v rejstříku není“ ze skupiny 2, chybné „není“ schová předka natrvalo.

**Brzda u `slusne.py curl -L`** (mezera zjištěná 2026-12-05, týká se i upstreamu). `-L`, `--location` a `--location-trusted` brzda z příkazu vyjme (i ze sloučených voleb jako `-sSLo`) a přesměrování sleduje sama: z `-w` čte `%{redirect_url}`, cíl pustí přes `pockej()` (tím přes `zakaz()` a čekání) a teprve pak pošle další dotaz. Zakázaný cíl (`digi.ahmp.cz` z `katalog.ahmp.cz`) se tak zastaví dřív, než se stáhne. Chování jako u curl -L: po 301/302/303 další dotaz bez dat formuláře (GET), po 307/308 s daty; `--max-redirs` platí, nejvýš 20; vlastní `-w` se vypíše jen po posledním skoku. Starý curl bez `%{stderr}` (< 7.63) a `-w @soubor` s `-L` brzda odmítne, protože by cíl neviděla. Zavržené varianty: ověřit cíl dotazem předem (dvojí dotaz na archiv, u POST nemožné) a nechat `-L` curlu s kontrolou až po stažení (zakázaný web by se už stáhl). Známé rozdíly proti curl -L: cookies jen z `-b` řetězce (bez souboru) mezi skoky nepřežijí, u `-O` vznikne soubor i z těla přesměrování. `ahmp_search.sh` používá `-b`/`-c` se souborem, tam to nevadí. Test `tests/brzda/test_curl.py` (20, z toho 10 nových).

**Skupina 3, drobné opravy** (`git merge-file` se základem `0fb0c03`):
- Převzato beze změny: `vyrez.py` (nepřepíše vlastní vstup), `napady.py` (nepřesná data „před/asi…“ a datum zdroje v závorce nejsou datum události), `policie_prihlasky.py` (`.JPG`), `anno_snap.py` (srozumitelná hláška místo `KeyError`), `web/scripts/overit.mjs` (Windows: konec bez `process.exit()`), `npm run nahled` s `astro preview --ignore-lock` (ověřeno v `dist/cli/preview` nainstalovaného Astra 7).
- `ramecek.py`: upstreamové kontroly (chybějící výřez, `--pozn` bez textu, rámečky jako čísla, prázdný vstup) spojené s naším `--vyrez`.
- `mista.py`: upstream řeší Nominatim, my geokódujeme přes Mapy.com, proto převzata myšlenka, ne kód: `mapy()` při 5xx nebo chybě sítě jednou počká a zkusí znovu, 429 nezkouší, 401/403 (špatný klíč) projde beze změny; nedostupný geokodér nebo zastavení brzdou skončí jednou větou a uloží hotová místa. `pridej "Název" --souradnice šířka,délka` zapíše ruční bod (`"rucne": true`, `znovu` ho nepřepíše). Nový test `tests/mista/test_mista.py` (11).
- `verze.py`: upstream hledá skill v Claude desktop jako `…/rpm/plugin_*/skills/rodokmen/VERZE`; náš plugin má `shared/VERZE` a na macOSu leží v `~/Library/Application Support/Claude/local-agent-mode-sessions/<účet>/<session>/rpm/plugin_*` (ověřeno na tomto počítači; upstream uvádí `Claude-Data`). `desktop()` proto hledá v `Claude-Data` i `Claude`, přidán vzor `*/*/*/rpm/plugin_*` a náš plugin pozná podle `skills/rodokmen/SKILL.md`; vrací cestu ke `shared/`. Test v `tests/verze/test_verze.py` (10b), běží jen mimo sandbox.
- Nepřevzato: `pripravit-apache` v `package.json` (patří k bráně `.htaccess`, ta je jen na přání).

## Sčítání lidu: upstreamové PR #255, část #189 a soupis 1651 z #89 (2026-12-07)

Uživatel 2026-12-07 zadal pokračovat v přebírání a k sčítání se podívat i na `sarsonj/rodokmen-skill#189` a `#89`. Všechny tři PR jsou v upstreamu otevřené a nesloučené (hlavy `7fb2049`, `9a08bec`, `efdb929`; upstream `main` stál dál na `57b6964`). Lokálně jsou jako `refs/remotes/upstream-pr/<číslo>` (`git fetch upstream 'refs/pull/<n>/head:refs/remotes/upstream-pr/<n>'`, `allowed_domains` `github.com`).

- **#255 převzat z hlavy PR** (doporučení z 2026-12-06, varianta (a)): nový `shared/reference/scitani.md`, `portafontium.py scitani`/`domy` (náš soubor byl shodný se základem PR, sloučení bez konfliktu), řádek nápovědy `soal_zoomify.py`, odkazy v `data.md`, `matriky.md`, `metodika.md` (milníky 1857–1930), `portaly.md` (odstavec MZA o operátech přesunut do `scitani.md`), `SKILL.md`, test `tests/portafontium/test_scitani.py` s uloženými stránkami (29/29). Sloučeno `git merge-file` se základem `9dce315` (0.11.1).
  - V `SKILL.md` zůstala naše lhůta úmrtí 75 let v archivu (PR má 30, to je lhůta matričního úřadu; `matriky.md` → Lhůty).
  - **Nepřevzata ukázka** (zápis sčítání 1921 se zástupným obrázkem v `template/ukazka/`): počká na sloučení v upstreamu, aby se ukázka nepřebírala dvakrát. Platí i dřívější „nepřebírat `template/ukazka/osoby.py` z upstreamu“.
  - Riziko: když správce PR sloučí změněný, `scitani.md` a `portafontium.py` se budou přebírat znovu proti tomuto stavu (hlavička „Původ“ v `scitani.md` nese hlavu PR).
- **Z #189 jen poznatky o sčítání**, přepsané do `scitani.md` (*Jak arch vytěžit*: celá domácnost, další domy stejného příjmení, pak křty, protože vztah ze sčítání rodiče nejmenuje; indexy MyHeritage jen jako ukazatel, místo zúží uživatel ručně) a jednou větou do odrážky o sčítání v `SKILL.md`. Jeho samostatná sekce „Sčítání lidu“ v `portaly.md` se nepřebírala – byla by druhým místem vedle `scitani.md`.
- **Z #89 jen soupis poddaných 1651** v `portaly.md` (*Starší prameny*: PDF edic NA zdarma ke stažení uživatelem, nejdřív seznam zachovaných panství v úvodu, rozbitá diakritika z `pdftotext`, stránka jako obrázek, zápis s ztotožněním obvykle `prob`).
- **Brno a Ostrava** se ze sekce *Sčítání lidu* v `prameny.md` (dějiny domu) přesunuly do `scitani.md`, stejně jako pasti (údaje o domě na různých snímcích, Fremden-Tabelle 1857, vlastník domu až 1910 a 1921). V `prameny.md` zůstal odkaz a jen to, co patří k domu. Věta „kopírovat podmínky nedovolují: čte uživatel“ u digi.ceskearchivy.cz z `prameny.md` vypadla s přesunem; `scitani.md` odkazuje na postup z `portaly.md` (SOA Třeboň).
  - Zavrženo: věta „Sčítání 1857–1880 nemusí být pro každý soudní okres online, 1890–1921 obvykle ano“ – `scitani.md` ji z ověření na portálech nahrazuje přesnějším „u obce bývá jen některý rok“.
  - `brno_scitani.py` tu dál není; `scitani.md` to říká a radí hledat ručně.
- **Rozpor (předchozí, ne z tohoto kroku; vyřešen 2026-12-07, viz „SOA Třeboň: podmínky sjednocené“):** `podminky.md` a `podminky.json` u `digi.ceskearchivy.cz` píšou „kopírovat se nesmí, snímky čte uživatel“, kdežto `portaly.md` (skupina 1) dovoluje podle výkladu správce skillu snímek obrazovky přiblíženého zápisu tempem člověka, s rozhodnutím uživatele. Čeká na rozhodnutí uživatele (`docs/todo.md`).
- **Ověřeno:** `test_scitani` 29/29, `test_obec` 13/13, `test_aktualizace` 23/23, `test_curl` 20/20, `test_cisla` 88/88, `test_export_domy` 13/13, `test_novy_projekt_dum` 12/12, `tests/podminky/*` rc=0. **Neověřeno:** `portafontium.py scitani`/`domy` naživo (autor PR ověřil 26. 11. 2026), ostatní portály ze `scitani.md` (autor ověřil 12. 11. 2026).

## Odkaz do ARONu přes soubor TILE a `aron_img.py opravit-odkazy` (z PR #89, 2026-12-07)

Uživatel 2026-12-07 schválil převzetí (varianta „převzít i s opravou starých odkazů“; zavržené: jen oprava nových odkazů – staré by zůstaly chybné; nepřebírat). Chyba: `aron_img.py <apu> link <n>` skládal odkaz z id souboru typu PUBLISHED v prvním digitálním objektu svazku; prohlížeč ARONu snímek najde jen podle souboru TILE se stejným `order` a s PUBLISHED otevře knihu na prvním snímku. Chyba je tichá – odkaz funguje, jen vede jinam. Autor PR a jirihajek ji ověřili naživo (svazek 3c5b5b19: starý odkaz snímek 1/203, nový 49/203; 48 odkazů na dvou projektech).

- **Převzato ručně z hlavy PR `efdb929`** (náš `aron_img.py` se od základu 0.7.0 hodně změnil): `link` hledá TILE ve všech digitálních objektech svazku (nová funkce `odkaz_tile`), nový podpříkaz `opravit-odkazy [--zapsat]` – bez `--zapsat` jen náhled, nejasné případy (soubor ve svazku není, svazek nejde načíst, snímek bez dlaždic) vypíše jako „nevím“ a nemění.
- **Odchylka od PR:** zápis přes `zapis.zapis("zaznamy", klíč, {"odkaz": …}, sloucit=True)` v témže procesu místo spouštění `zapis.py` přes `subprocess`, ve shodě s doporučením převzít z #189 zápis přes `zapis.zapis()`. `import zapis` až při zápisu, protože zapis.py při importu ověřuje složku projektu (`data/STAV.md`).
- Návod: `portaly.md` (ARON, odkaz na snímek) a řádek nástroje v `SKILL.md`. **Do CHANGELOG při vydání:** oprava odkazů a výzva po aktualizaci spustit `python3 -I tools/aron_img.py opravit-odkazy` (náhled), pak `--zapsat`.
- **Ověřeno:** nový `tests/aron/test_odkazy.py` 11/11 offline (popis svazku v mezipaměti dočasného projektu; proti původnímu kódu 9 z 11 selže), `test_aktualizace` 23/23, `tests/podminky/*` rc=0, `test_hlidac` 94/94. **Neověřeno:** `opravit-odkazy` proti živému ARONu a na skutečném projektu uživatele.

## SOA Třeboň: podmínky sjednocené podle výkladu v `portaly.md` (2026-12-07)

Rozpor: `podminky.md` (řádek SOA Třeboň, „Jen číst – kopírovat se nesmí“) a `podminky.json` (`digi.ceskearchivy.cz`, `proc`, `jinak`: „snímky čte uživatel“) proti `portaly.md` (SOA Třeboň, „Podmínky archivu“), který podle výkladu správce skillu dovoluje čtení v prohlížeči a snímek obrazovky přiblíženého zápisu tempem člověka a rozhodnutí nechává uživateli. Uživatel 2026-12-07 rozhodl sjednotit podle `portaly.md` – je to novější rozhodnutí (skupina 1, „Výklad podmínek archivu“) a `podminky.*` ho jen nedohnaly. Zavrženo: sjednotit podle `podminky.*` (z `portaly.md` a `scitani.md` vypustit snímek obrazovky, čte jen uživatel).

- `podminky.md`: nová hodnota sloupce Čtení **V prohlížeči** (v legendě: nástroj archiv odmítá, AI čte tempem člověka, je to výklad správce skillu, rozhoduje uživatel); řádek SOA Třeboň ji používá a poznámka odkazuje na `portaly.md`. Sloupce Obrázky („souhlas“) a Za peníze („jen prohlížet“) beze změny.
- `podminky.json`: `dotazy` a `obrazky` dál `false` (nástroj archiv blokuje, brzda platí); přepsané `proc` a `jinak` – nejdřív výklad uživateli, při souhlasu čtení v prohlížeči, jinak čte či pošle uživatel nebo FamilySearch.
- **Ověřeno:** `tests/podminky/*` rc=0, `test_aktualizace` 23/23, `test_hlidac` 94/94.

## Z PR #89: kontroly v `kontrola.py` a filiální vsi v `matriky.md` (2026-12-07)

Uživatel 2026-12-07 schválil začít zbytek `sarsonj/rodokmen-skill#89` (hlava `efdb929`, základ 0.7.0) malými kusy: `kontrola.py` a `matriky.md`. Převzato ručně, náš `kontrola.py` je proti 0.7.0 hodně změněný.

- **Dítě předka zapsané jako jeho sourozenec** (upstream #68): funkce `dite_predka` a `tvary_jmena`; boční příbuzný s `k` = předek a textem „Syn/Dcera/Dítě <křestní jméno toho předka>“ dostane upozornění, že patří ke `k // 2`. Hrubé porovnání 1. a 2. pádu – jen upozornění, ne chyba.
- **Přepis** (upstream #74): naše kontrola už hlásila neznámé klíče a chybějící `cs`; nově i chybějící `orig`, a neznámý klíč už nezakryje hlášku o chybějícím `cs` (dřív `elif`).
- **Svazek bez `portal`** (upstream #37; doklad od rodiny nebo z badatelny) nehlásí u zápisu chybějící odkaz na snímek.
- **`matriky.md`:** kniha (hlavně zemřelých) mateřské fary nemusí zapisovat filiální vsi – před procházením celé knihy ověřit na 3–4 vzorcích. Příklad Bělá pod Bezdězem je z PR (neověřeno námi).
- **Ověřeno:** nový `tests/kontrola/test_pr89.py` 7/7 (proti původní `kontrola.py` 2/7), `test_cisla` 88/88, `test_domy` 12/12, `test_knihy` 3/3.

## Z PR #89: `zapis.py --smazat` (2026-12-07)

Uživatel 2026-12-07 schválil převzít z `sarsonj/rodokmen-skill#89` (upstream #54, hlava `efdb929`) příkaz `zapis.py --smazat <klíč>` pro zápis, který se ukázal jako omyl (cizí rodina). Dřív šel odstranit jen ruční úpravou JSON, kterou skill zakazuje.

- **Co dělá:** odebere položku ze `zaznamy`, `prepisy` a `zvyrazneni` (zbytek souborů doslova, pojistka porovná výsledek s očekávaným), `vyrezy/<klíč>.jpg` a `zdroje/<klíč>.jpg` přesune do `pracovni/smazano_<datum>/` (jdou vrátit). Citace v `osoby.py`, `pribeh.md`, `zajimavosti.md` nebo `web.json` mazání zastaví; zmínky v deníku a dalších `.md` jen ohlásí.
- **Úpravy proti upstreamu:** náš `zapis.py` se od 0.7.0 rozešel (zámky, `zapis_atomicky`), proto port ručně: mazání pod zámky všech tří souborů naráz a atomický zápis; když tentýž klíč smaže den podruhé, starší výřez se nepřepíše (přípona s časem); rozhraní `--smazat` ponecháno jako v upstreamu (ne podpříkaz bez pomlček jako `odkaz`, `ged`), ať se dál dobře slučuje.
- **Nepřevzato z téhož diffu:** kontrola přepisu (jen `orig` a `cs`) – tu už `main()` má.
- **Ověřeno:** nový `tests/zapis/test_smazat.py` 11/11 (upstream test nemá).

## Z PR #89: „Další děti“ na stránce předka a pravidlo pro `SIDE` (2026-12-07)

Uživatel 2026-12-07 schválil převzít z `sarsonj/rodokmen-skill#89` (upstream #69, hlava `efdb929`) celou úpravu: stránka předka ukazovala jen dítě v linii, jeho sourozenci (v `SIDE` u dítěte) na ní chyběli a rodič vypadal jako s jedním dítětem.

- **Web** (`shared/template/web/src/pages/osoba/[slug].astro`, upstreamový patch sedl beze změny): pod dítětem v linii řádek „Další děti“ = boční příbuzní dítěte, jejichž `t` začíná „Bratr“/„Sestra“. Nevlastní sourozence vynechává (nevíme, po kterém rodiči jsou). Nadpis „Příbuzní mimo přímou linii“ → „Sourozenci a další příbuzní“.
- **`data.md`:** pravidlo `k` = předek, jehož je příbuzný sourozencem, a `t` začínat vztahem. Bez něj by řádek fungoval jen náhodou; doplňuje kontrolu „Syn/Dcera <jméno předka>“ převzatou dřív („Z PR #89: kontroly“).
- **Vědomé omezení:** závislost na prvním slově `t`; sourozenec popsaný jinak se v řádku neukáže a `kontrola.py` na chybějící „Bratr/Sestra“ neupozorní. Ukázka (`template/ukazka/osoby.py`) konvenci už dodržuje.
- **Ověřeno:** `export_web.py` nad ukázkou a stejný filtr v Pythonu – rodiče předků 8 a 26 dostanou sourozence (Marie, Václav; Antonín). Sestavení webu Astrem neověřeno (závislosti webu tu nejsou nainstalované).

## Z PR #89: `overit.py` do čtverce 1900 × 1900 s překryvem 8 % oblasti (2026-12-07)

Uživatel 2026-12-07 schválil převzít z `sarsonj/rodokmen-skill#89` (upstream #37, hlava `efdb929`) změnu výstupu `overit.py`: polovina se zmenšovala/zvětšovala na šířku 1900 px bez ohledu na výšku (úzký pruh → 1900 × 7600, drahé na kontext) a poloviny se překrývaly o pevná 2 % stránky (u malého výřezu skoro celý výřez, u velkého málo).

- **Převzato:** `-resize 1900x1900` a překryv `PREKRYV = 0.08` podílu oblasti; struktura `main()` s kontrolou argumentů až po odebrání přepínače – tím mizí vědomě přijatý pád `overit.py <snímek> <výřez> --kontrast` bez prefixu (viz výš „`overit.py`: naše druhá nápověda smazána“), teď vypíše nápovědu.
- **Ponecháno naše:** `--kontrast` (stejný recept jako `vyrez.py`); upstreamový `--vylepsit` se posuzuje zvlášť.
- **Ověřeno:** nový `tests/vyrez/test_overit_rozmery.py` 5/5 (proti původní `overit.py` 3/5), `tests/vyrez/test_kontrast.py` 8/8.

## Z PR #89: `--vylepsit` vedle `--kontrast` (2026-12-07)

Upstream (`sarsonj/rodokmen-skill#89`, upstream #37, `efdb929`) přidal do `overit.py` a `vyrez.py` přepínač `--vylepsit` pro vybledlé a tmavé snímky: šedá, `-clahe 25x25%+128+4` (jen ImageMagick 7.0.8-24+, jinak vynechá), `-contrast-stretch 1%x50%`, `-level 5%,70%`, `-unsharp`. My máme na vybledlé písmo `--kontrast` (`-contrast-stretch 2%x35%`).

- **Rozhodnutí uživatele 2026-12-07: oba přepínače vedle sebe.** Doporučoval jsem nepřebírat (dva přepínače na tutéž věc, upstreamový recept na skutečném snímku nevyzkoušený, v `matriky.md` zkušenost, že pevné `-level` slabý inkoust spíš smazalo); uživatel zvolil přidat jako druhou možnost. Rozlišení v návodu (`matriky.md`, Vybledlé písmo): `--kontrast` vybledlé písmo, `--vylepsit` tmavý nebo nerovnoměrně osvětlený snímek; nevíš-li, `overit.py` s každým zvlášť.
- **Spolu nejdou** – obě úpravy naráz nedávají smysl, nástroj odmítne a nic neuloží.
- **Jediné místo receptů:** `KONTRAST` a `vylepseni()` jsou ve `vyrez.py`, `overit.py` je importuje přes `uprava_z_argumentu()` (dřív měl `overit.py` kopii receptu `--kontrast`).
- **Ověřeno:** `tests/vyrez/test_kontrast.py` 13/13 (5 nových případů), na syntetickém bledém snímku a ImageMagicku 7.1.2 (větev bez CLAHE neověřena). Který recept je lepší na skutečné matrice, neověřeno.

## Z PR #89: `vyrez.py` si pamatuje oblast, `ramecek.py --stranka` (2026-12-07)

Uživatel 2026-12-07 schválil převzít z `sarsonj/rodokmen-skill#89` (upstream #37, `efdb929`) pamatování oblasti výřezu. Dřív se rámeček v souřadnicích stránky dal zadat jen s `--vyrez` (převzato z `dejiny-domu-skill`), kde pomocník musel znovu opsat čtyři čísla oblasti; nejčastější chyba byla souřadnice stránky bez `--vyrez`.

- **`vyrez.py`** po uložení zapíše oblast do `pracovni/vyrezy_oblasti.json` (na web nejde; celá stránka = `[0, 0, 1, 1]`). Zápis přes dočasný soubor, bez zámku: dva výřezy v téže chvíli si záznam přepsat mohou, pak `ramecek.py --stranka` oblast nenajde a požádá o `--vyrez` – vědomě přijato, zámek z `zapis.py` by vyžadoval projekt s `data/STAV.md` i v testech nástroje.
- **`ramecek.py --stranka`** bere oblast odtud; náš `--vyrez` zůstává (u výřezů ze starší verze) a sám znamená souřadnice stránky. Bez obou po zápisu připomene, že souřadnice bral jako výřez.
- **Rozdíl proti upstreamu:** jejich `--vyrez` jde jen s `--stranka`; u nás `--vyrez` funguje i samo (zpětná kompatibilita s dosavadními návody a projekty).
- **Ověřeno:** `tests/vyrez/test_ramecek.py` 8/8 (5 nových případů).

## Z PR #89: přípona výstupu v `ebadatelna.py snimek` (2026-12-07)

Uživatel 2026-12-07 schválil převzít z `sarsonj/rodokmen-skill#89` (`efdb929`) kontrolu ve `snimek()`: výstup musí mít příponu `.jpg`, `.jpeg` nebo `.png`. Dřív `snimek 123 5 nahled` (bez výstupu) uložilo snímek do souboru „nahled“ bez přípony a náhled se neudělal. Kontrola běží před stažením i před mezipamětí.

- **Ověřeno ručně** v dočasném projektu: `snimek 123 5 nahled` a `a-snimek 77 2 0.1,0.1,0.5,0.5` skončí kódem 1 s hláškou a příkladem, bez sítě, nic nevznikne. Druhý směr (platná přípona projde dál) bez sítě a bez snímku v mezipaměti otestovat nejde; nástroj je navíc pro eBadatelnu vypnutý (robots.txt od 2. 11. 2026).
- **Tím je PR #89 vyřízený celý** (kromě soupisu 1651 a kontrol převzatých dřív): odkazy do ARONu, kontroly, `zapis.py --smazat`, „Další děti“, obrazové úpravy, tato kontrola.

## Z PR #189: zápis svazku přes `zapis.zapis()` (2026-12-07)

Uživatel 2026-12-07 schválil převzít ze `sarsonj/rodokmen-skill#189` zápis svazku. Příkaz `svazek` v `portafontium.py`, `aron_img.py` a `ebadatelna.py` (i `a-svazek`) dřív načetl celý `data/svazky.json` a uložil ho zpět vlastním `json.dump`: přeformátoval celý soubor (jiné odsazení, v historii změněný celý soubor) a bez zámku mohl přepsat souběžný zápis. Teď jde přes `zapis.zapis("svazky", …)`, který pod zámkem změní jen tu jednu položku a zbytek souboru nechá doslova. Jiné nástroje `svazky.json` celý nepřepisují (ověřeno grepem; `zarad.py` už šel přes `zapis.py`).

- **Rozdíl proti upstreamu: `sloucit=True`.** Naše `zapis.zapis()` odmítne nahradit položku, které by ubyla pole (u svazku např. ručně doplněný seznam obcí). Opakované `svazek` by bez sloučení skončilo chybou, s `prepsat=True` by ruční pole smazalo; sloučení obnoví pole od nástroje a ruční nechá. Upstreamový zápis položku nahrazuje celou.
- **`portafontium.py svazek <kniha> vypis`** převzato: jen vypíše položku, nic nezapíše. Větev pro dům ze sčítání (#255) zachována, zápis má společnou funkci `zapis_svazek()`.
- **`import zapis` až uvnitř funkce:** `zapis.py` při importu ověří, že běží v projektu (`data/STAV.md`); ostatní příkazy nástrojů tak fungují i mimo projekt. Proto `tests/portafontium/test_scitani.py` nově kopíruje nástroje do dočasného projektu se `STAV.md` (dřív nastavoval jen `pf.ROOT`).
- **Ověřeno:** `tests/zapis/test_svazek.py` 8/8 (upstreamový test přepsaný na dočasný projekt, navíc ručně doplněné pole a eBadatelna; na nástrojích před změnou spadne), `tests/portafontium/test_scitani.py` 29/29, `tests/zapis/test_smazat.py` 11/11, `tests/aron/test_odkazy.py` 11/11. `aron_img.py svazek` jen přeložen (`py_compile`), bez sítě nespuštěn.

## Z PR #189: rady k portálům a limity krajských Krameriů (2026-12-07)

Uživatel 2026-12-07 schválil převzít ze `sarsonj/rodokmen-skill#189` všechny rady do `portaly.md` (oddíl o sčítání lidu už je ve `scitani.md`, viz „Sčítání lidu: upstreamové PR #255, část #189 a soupis 1651 z #89“):

- **SOA Třeboň:** ověření člověka ALTCHA (od 10. 11. 2026) řeší jen uživatel; adresa `…/<x>/<y>/100/0` otevře snímek ve 100 %; na stránce místa jsou i pozemkové knihy a kroniky (sčítání tam už zmíněné bylo).
- **Porta fontium:** stránky nestahovat přes `slusne.py curl` (403 → brzda zastaví portál na 30 minut); knihy bez popisu nejdřív přes `nahled`; kroniky jen v prohlížeči. **Úprava proti upstreamu:** upstream píše, že `portafontium.py` umí jen matriky (i sčítání v prohlížeči); u nás umí od převzetí #255 i sčítání.
- **ZA Opava:** snímek o 1–2 vedle (ověřit číslo vpravo nahoře před `odkaz`); indexy MyHeritage jako rozcestník s odkazem na `soukromi.md`, Placené a cizí služby (oddíl ověřen, existuje).
- **Krajské Krameriusy** (JVK, SVK Plzeň, MZK) přes API v7 a `slusne.py curl`; v `slusne.py` limit 10 s pro `kramerius.cbvk.cz` a `kramerius.svkpk.cz` (MZK zůstává na výchozích 2 s – upstream ji nebrzdí). Navíc věta, že obrázek do výstupu jde až po kontrole licence (`podminky.md`), jako u `kramerius.py`.
- **Ověřeno:** `_skupina()` vrací pro oba servery 10 s; `tests/brzda/test_curl.py` 20/20, `test_hook_windows.py` 3/3, `test_hlidac.py` 94/94, `test_prohlizec.py` 11/11, `test_z_chromu.py` 6/6. `test_brzda.py` a `test_mezipamet.py` v sandboxu padají na bind portu (známé, sekce přebírání v `todo.md`). Rady samy na portálech neověřeny – převzaté ze zkušenosti autora PR.

## Z PR #189: rady pro pomocníky v `SKILL.md` a výřez v `anno_snap.py` (2026-12-07)

Uživatel 2026-12-07 schválil převzít poslední body ze `sarsonj/rodokmen-skill#189`. Tím je PR #189 vyřízený celý (sčítání dřív, zápis svazku a rady k portálům týž den); jeho změna `zapis.py` (funkce `zapis()`) u nás už byla.

- **`SKILL.md`, pomocníci:** přehled nových výřezů přes `magick montage` před zápisem; dočasné odkazy `nova1`, `nova2` na nové osoby místo odhadnutých čísel; proč jen jeden pomocník v prohlížeči (Claude in Chrome má jednu skupinu karet) a čtení přiblížené na 100 %. Sepsáno stručněji než upstream; věta o sčítání v pravidlech kvality u nás už byla. `SKILL.md` 43,3 → 43,9 KB.
- **`anno_snap.py`:** stránka bez výřezu (`snippets` prázdné, typicky abecední rejstříky seznamů ztrát) nebo s nečekanou adresou obrázku se přeskočí; když výřez nemá žádná stránka, skončí hláškou s radou místo pádu. Navíc oprava naší hlášky: „ne na stránce None“ už nevznikne, hláška o jiné stránce jen při zadané stránce, která mezi shodami není.
- **Ověřeno:** `anno_snap.py` offline s podvrženými odpověďmi API (dobrá stránka, bez výřezu, jiná stránka, žádná shoda – 4 případy podle očekávání, pomocný skript ve scratchpadu, do testů nepřidán); `tests/anno/test_ztraty.py` 8/8. Rady v `SKILL.md` na živém projektu neověřeny.

## Číslo vydání po přebírání upstreamu 0.10.0 → 0.12.1: 0.10.3 (2026-12-07)

Rozhodl uživatel 2026-12-07. Poslední naše vydání je 0.9.9; nevydaná práce na `feat/upstream-archivy` přináší nové funkce (sčítání lidu, export GEDCOM, `zapis.py --smazat`, převzaté PR #89 a #189). Upstream (`sarsonj`) má tagy `v0.10.0`–`v0.10.2`, `v0.11.0`, `v0.11.1`, `v0.12.0`, `v0.12.1` (ověřeno `git ls-remote --tags upstream` 2026-12-07); `v0.10.3` není u upstreamu, u nás ani lokálně.

- **Zvoleno 0.10.3:** zvedá prostřední číslo (nové funkce) a nekoliduje s žádným upstreamovým tagem (pravidlo v `docs/vydani.md`).
- **Zavržené:** 0.13.0 (doporučoval Claude – první volné číslo nad upstreamem; uživatel zvolil číslo bližší naší řadě), 1.0.0 (signál stability, který nikdo nechtěl dávat), 0.9.10 (nové funkce by zvedly jen `Z`, plete se s 0.9.1), 0.10.0 (střet tagu).
- **Vědomý důsledek:** číslo neodpovídá upstreamu – 0.10.3 obsahuje víc než upstreamové 0.12.1 v převzatých částech; CHANGELOG to řekne. Upstream by teoreticky mohl `v0.10.3` vydat později (jeho řada je na 0.12) – před vydáním znovu ověřit `git ls-remote --tags upstream`. Kontrola verzí (`verze.py`) porovnává s posledním vydáním `vmi43/rodokmen-skill`, 0.10.3 > 0.9.9 nabídne aktualizaci správně.
- **Provedení (2026-12-07):** vydáno z `feat/upstream-archivy` (PR #17, merge `6e3ad05`, tag a vydání `v0.10.3`), ne z `chore/release-0.10.3` podle `docs/vydani.md`, krok 1 – práce ještě nebyla v `main`, větev pro vydání by jen zdvojila PR. **Jen výjimka:** uživatel 2026-12-09 rozhodl, že postup zůstává – vždy `chore/release-X.Y.Z` z `main`, nevydaná práce se nejdřív sloučí vlastním PR (`docs/vydani.md` se nemění). Na pokyn uživatele „rovnou vydat“ bez testů mimo sandbox a bez zkoušky aktualizace projektu (`npm run build`); `tests/podminky/*` všech 17 rc=0. Smazání vzdálené větve auto mode zamítl, smazal ji uživatel.
- **Vyvrácená domněnka (z 2026-11-27, verze 0.9.7):** že `~/.claude/plugins/installed_plugins.json` po `/reload-plugins` zůstává na staré verzi. 2026-12-09 po `/reload-plugins` ukazuje 0.10.3 – kontrola v `docs/vydani.md`, *Ověření*, platí beze změny.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: odkazy v `platnost.py` a `podminky.py` (2026-12-10)

- **Co a proč:** dvě chyby, které upstream opravil a které jsme měli i my. `podminky.host_z` padal s `AttributeError` na adrese bez hostitele (`/obec/`, `//obec/`, `https://`, ` /x/`) a shodil tím `export_web.py` i `kontrola.py`; `platnost.chyba_odkazu` pustil `/\cizi.example/x` a `/<tab>/cizi.example/x`, které prohlížeč čte jako `//cizi.example/x`, tedy odkaz na cizí server (upstream #62 bod 1). Obojí lokálně zopakováno před opravou.
- **Převzato:** `tvar_odkazu` a hláška „vede na cizí server“ v `chyba_odkazu` (upstream `50619b8`, `f66dc86`, `7e36d8f`, `0dea230`; pomocnou `_cizi_server` jsme vložili přímo do `chyba_odkazu`, protože ji u nás nic jiného nevolá), `host_z` vrací prázdný text místo pádu. Test `tests/podminky/test_platnost_odkazy.py` z upstreamu, doplněný o `host_z`; na starém kódu selže (3 ze 6), na novém projde.
- **Nepřevzato:** `chyba_adresy_menu` a její test – patří k `menu.navic` (skupina 6, nerozhodnuto). Tvary cizího serveru upstream změřil v Chrome 158; u nás neověřeno v prohlížeči.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: `mista.py ruian` (2026-12-10)

- **Co a proč:** `ruian` nenašel dům s evidenčním číslem (chata, „Osada ev. 7“) a „Dlouhá 12“ nenašel dům zapsaný v RÚIAN jako „Dlouhá 12/3“ (čp. s orientačním číslem). Upstream to opravil v `0f4aab7` (vzor „Ulice čp/%“) a `38799c8` (evidenční číslo).
- **Převzato:** `EVIDENCNI` a `vzory_adresy` beze změny; `adresni_mista` je volá a záložní hledání jde přes jejich `zaloha`. Čp. a ev. č. jsou dvě řady čísel – dotaz s „ev.“ hledá jen ev. č., bez něj jen čp. Hláška `ruian` a nápověda nástroje uvádějí tvar „Osada ev. 7“, `skills/dum/SKILL.md` ho zmiňuje u chaty. Test `VzoryAdresyTest` v `tests/podminky/test_mista.py` (upstreamový případ přepsaný na přímé volání, k tomu „Dlouhá 12“ a hledání bez sítě s napodobeným `ruian_q`); na starém kódu selže.
- **Nepřevzato:** adresa služby `ags.cuzk.cz` → `ags.cuzk.gov.cz` z téhož upstreamu – nejdřív ověřit (skupina 2). Živě proti RÚIAN neověřeno, jen tvar dotazů.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: `soal_zoomify.py` (2026-12-10)

- **Co a proč:** úroveň Zoomify se počítala jako `len(dims) - 1 - zmenseni`. Zmenšení větší, než kolik má kniha úrovní, dalo záporný index – Python vzal úroveň od konce, tedy plné rozlišení, ale čísla dlaždic se počítala pro jinou úroveň, takže se stáhly špatné dlaždice a server dostal zbytečné dotazy. Upstream to opravil v `9325e8b`.
- **Převzato:** funkce `urovne` (rozměry úrovní od jedné dlaždice po plné rozlišení) a `uroven` (zmenšení nad počet úrovní = nejmenší náhled) beze změny, `main()` je volá; v nápovědě věta o větším zmenšení. Test `tests/zoomify/test_soal_zoomify.py` (upstreamový `tests/test_soal_zoomify.py` přepsaný na náš styl, k tomu snímek menší než dlaždice, volitelný argument se složkou nástrojů): 7/7, proti nástroji z `HEAD` 0/7.
- **Nepřevzato:** volby `--oblast` a `--rozmer` a změna věty o blokaci SOA Litoměřice z téhož souboru upstreamu – nejsou součástí opravy (skupiny 2–7). Živě proti serveru archivu neověřeno, jen výpočet úrovní.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: `kramerius.py` (2026-12-10)

- **Co a proč:** čtyři chyby, které upstream opravil a které náš nástroj (převzatý z `e1cd204`) měl také:
  - filtr `datum_begin` v NK vyřadil všechna čísla periodik – mají `datum_begin` 0 a rok jen v poli `rok` (`97c6c36`);
  - `text` četl OCR vždy přes ČDK, ta u díla ve víc knihovnách řídí přístup přísnější kopií a vrátí 403, i když NK text vydá (`1914b44`); OCR v UTF-16 četl jako UTF-8, text se rozsypal (`ad26a5e`);
  - výpis NK hlásil `private+DNNT` i u štítku „covid“ (dnes jen terminál), protože `dnnt=true` platí i pro něj;
  - výpis ČDK určoval přístup podle pole `accessibility`, které v ČDK neplatí (VKOL „onsite“ hlásí public) – upstream přešel na `licenses.facet`.
- **Převzato:** `nk_dotaz` a `DATUM_BEGIN`, `adresa_textu`, `dekoduj`, logika štítků v `hledej_nk` a přístupu v `hledej_cdk` beze změny; nápověda podle upstreamu. `text` zjistí knihovny stránky v ČDK, čte z NK, když ji má, a při 403/404 zkusí ČDK; když text nevydá nikdo, skončí jednou větou (upstreamová verze prochází i Krameria mimo ČDK, ty nepřebíráme).
- **Test:** `tests/podminky/test_kramerius.py` rozšířen o upstreamové případy `nk_dotaz`, `adresa_textu`, `dekoduj` a o vlastní třídu `SitTest` s napodobeným `get()` (dotaz do NK, „covid“, licence v ČDK, text z NK v UTF-16, záloha přes ČDK, neveřejný text): 13/13, proti nástroji z `HEAD` 9 z 9 nových případů selže.
- **Nepřevzato:** nové příkazy a knihovny upstreamu (`knihy`, `stranky`, `--tituly`, Krameria mimo ČDK, `dnnt.py`), věta o zkomoleninách z OCR (odkazuje na oddíl `portaly.md`, který nemáme) a řádek o Chytilově adresáři v `prameny.md` – skupina 4. Živě proti NK a ČDK neověřeno.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: neplatný YAML v `SKILL.md` (2026-12-10)

- **Co a proč:** description v `skills/dum/SKILL.md` i `skills/rodokmen/SKILL.md` je hodnota bez uvozovek a obsahovala „Spouštěcí fráze: …“. Dvojtečka s mezerou uvnitř takové hodnoty je v YAML chyba (`yaml.safe_load` selže); Claude Code hlavičku snese, ale `npx skills` a katalogy skill nenajdou. Upstream to opravil v `ac89fbc`.
- **Převzato:** oprava textu podle upstreamu – „Spouštěcí fráze –“ místo „Spouštěcí fráze:“ v obou skillech.
- **Test:** vlastní `tests/podminky/test_skill_md.py` místo upstreamového `tests/test_skill_md.py`. Upstreamový se bez PyYAML přeskočí a PyYAML tu nainstalované není, takže by nic nehlídal. Náš test kontroluje pravidla YAML pro jednořádkové hodnoty bez uvozovek sám (bez závislosti), je-li PyYAML k dispozici, pustí navíc `yaml.safe_load`; projde všechny `skills/*/SKILL.md`, ne jen jeden, a hlídá i shodu `name` se složkou. Leží v `tests/podminky/`, aby ho pouštěl krok *Testy* v `docs/vydani.md`. 11/11, proti `skills/` z `HEAD` 2 chyby (oba skilly). Zavrženo: přidat PyYAML jako závislost testů – kvůli jedné kontrole zbytečné.
- **Nepřevzato:** varianta instalace přes `npx skills` v README upstreamu (týká se jejich jednoho skillu, náš plugin se instaluje přes marketplace) – patří k ostatním skupinám, pokud vůbec.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: barvy čísel a budov na mapách stabilního katastru (2026-12-10)

- **Co a proč:** `prameny.md` tvrdil, že červená čísla a červeně šrafované budovy na originální mapě znamenají reambulaci, že císařský otisk má čísla popisná a že na indikační skice je čp. vždy červeně. Upstream to na příkladech (Hlína, Lniště, Nežetice) vyvrátil (`1e4f678`, `e919737`, `0f4aab7`): pozemkové parcely jsou červeně a stavební černě už od mapování, otisk má čísla stavebních parcel, barvy čísel na skicách se liší skica od skici a hustota šraf stáří budovy neurčí. Podle starého textu by uživatel psal na web chybné „dům přibyl při reambulaci“ a mohl přečíst celou ves obráceně.
- **Převzato:** text oddílů *Originální mapa*, *Císařský otisk*, *Indikační skica* a odstavce o číslech bez „N°“ podle `eb7e19c`. Vlastní odstavec „Pro konkrétní dům je skica klíčová“ (z `b44597e`) zůstává, jen bez „červeně“. Totéž staré pravidlo bylo i v `portaly.md` (Archiv ČÚZK, *Čtení*) a upstream ho tam neopravil, protože takový oddíl nemá; sjednoceno s `prameny.md`, i barvy budov (spalná / nespalná).
- **Nepřevzato:** `legenda-katastru.md` s obrázkem a odkaz na ni (licence obrázku neověřena, viz `todo.md`); věta o lánových rejstříkích v `portaly.md` z `e919737` a úprava `aron_search.py scitani` z `0f4aab7` nejsou součástí této opravy (ostatní skupiny). Vzor „Ulice čp“ v `mista.py` z `0f4aab7` už je převzatý (skupina 1, `mista.py ruian`).
- **Test:** jen text; `tests/podminky/test_platnost_odkazy.py` a `tests/kontrola/*` kódem 0. Na skutečné mapě neověřeno, opírá se o upstreamové příklady.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: skryté obrázky v exportu (2026-12-10)

- **Co a proč:** na otevřeném webu (`prihlaseni.otevreny`) export skrývá snímky, které archiv bez souhlasu nedovoluje zveřejnit. Porovnával klíče s ohledem na velikost písmen, na macOS je ale `Z1.jpg` a `z1.jpg` týž soubor, takže snímek bez souhlasu mohl na web. Skryté úvodní foto (`uvod.foto`) se navíc nezkopírovalo, ale web ho zobrazil jako rozbitý obrázek. Upstream obojí opravil (porovnání přes `casefold`, `uvod` bez `foto` a `foto_popis`).
- **Převzato a rozšířeno:** úprava `uvod` podle upstreamu. Porovnání bez velikosti písmen u nás jde přes jednu funkci `je_skryty` na všech místech (zápisy, dokumenty, mapy, kopírování, úvodní foto). Upstreamová oprava sama nestačí: seznam skrytých se dál staví z názvů souborů ve `vyrezy/` a `podminky.py` hledá klíč přesně, takže u souboru `Z1.jpg` a zápisu `z1` se archiv nenajde a snímek se zveřejní i s `casefold`. `neverejne_obrazky` proto posuzuje klíče z dat (`zaznamy.json`, `mapy.json`, `dokumenty.json`) i názvy souborů a navíc i `zdroje/`: zápis jen s celým snímkem bez výřezu se předtím neskryl vůbec (nalezeno testem, upstream to má stejně). Zavrženo: převzít jen upstreamový `casefold` – test ukázal, že snímek s jinou velikostí písmen pak na web projde dál.
- **Test:** `tests/web/test_export_domy.py` o tři případy (jiná velikost písmen v názvu souboru, jen `zdroje/`, skryté úvodní foto): 16/16, proti `HEAD` všechny tři selžou a ve dvou se snímek opravdu zkopíruje na web. `tests/aktualizace` 23/23, `tests/podminky/*` a `tests/kontrola/*` kódem 0.
- **Nepřevzato:** `neverejne_fotky` (vlastní fotky s `verejne: false`), `prihlaseni.hosting`, obrázky dalších příběhů (`obrazek`) a ostatní nové funkce z téhož souboru upstreamu – skupiny 2–7. U nás další příběhy obrázek nemají, takže skrývat ho tam nebylo co.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: ikona hledání v menu (2026-12-10)

- **Co a proč:** menu webu má skupiny Úvod… | (u projektu s domy) Obec, Domy, Staré mapy | Rody… | Hledat. `global.css` dával odsazení doprava a ikonu ⌕ vždy třetí skupině (`.nav-group-3`). Bez domů je třetí skupina Hledat, s domy je to ale Rody…Co hledáme: ⌕ stála před každým z nich, odkaz Hledat ikonu neměl a doprava se odsunula celá skupina rodů. Skupina domů navíc neměla oddělovač, ten dostávala jen `.nav-group-2`.
- **Převzato a rozšířeno:** upstream opravil jen ikonu (selektor `.nav-group-3 a[href="/hledat/"]::before`), odsazení doprava nechal na třetí skupině. U nás `Base.astro` označí poslední skupinu třídou `nav-search` a `global.css` se o pořadí skupin neopírá: odsazení a ⌕ má `.nav-search`, oddělovač (na mobilu čára nahoře) každá další skupina. Číslované třídy `nav-group-N` zůstávají kvůli vlastním úpravám v projektech. Zavrženo: převzít jen upstreamový selektor – Hledat by s domy ikonu dostal, ale zůstal by vlevo a rody by se odsunuly doprava.
- **Test:** automatický test vzhledu není (testy webu nespouštějí npm ani Astro). Ověřeno v prohlížeči na statické stránce se skutečným `global.css` a značkováním podle `Base.astro`: starý stav s domy chybu ukázal, nový s domy má ⌕ jen u Hledat vpravo a oddělovače mezi všemi skupinami, bez domů je menu stejné jako dřív, na mobilu má každá další skupina čáru. Sestavením Astra neověřeno.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: `hlavni_dum: false` (2026-12-10)

- **Co a proč:** `hlavni_dum` v `web.json` určuje dům, který úvodní stránka ukáže jako kartu a mapa zvýrazní; bez něj první dům v pořadí. U projektu celé vsi nebo osady, kde jsou domy rovnocenné, upstream (`9812a9f`, #26) zavedl `"hlavni_dum": false` – žádný dům se nezvýrazní. U nás `false` fungovalo jen náhodou: `slugify(False)` dá „false“ a takový dům není, takže `mainHouse` vyšel `None`.
- **Převzato:** výslovná větev v `domy_web.py` (`False` → žádný hlavní dům) a popis klíče v `shared/reference/web.md`, kde `hlavni_dum` dosud nebyl popsaný vůbec. Upstreamový test s `kontrola.py` nepřevzat: naše `kontrola.py` `hlavni_dum` nekontroluje (upstreamová kontrola „není v `domy.py`“ patří k ostatním skupinám).
- **Test:** `tests/web/test_export_domy.py` o čtyři případy (`false`, prázdné, `"30"`, číslo `30`): 20/20. Proti `HEAD` projdou taky – chování bylo správné už předtím, selhalo by jen u domu s klíčem „false“. Oprava je pojistka a výslovné pravidlo, ne odstranění viditelné chyby.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 1: zastaralé texty u nás (2026-12-10)

- **Co a proč:** tabulka pro lidi `shared/reference/podminky.md` zůstala pozadu za vlastními rozhodnutími a za `podminky.json`: AHMP měl „Čtení: Nástroj“, ačkoli starý katalog skončil 30. 11. 2026 a nový `digi.ahmp.cz` je v `ZAKAZ`; ZA Opava a SOA Praha měly „Ručně“, ačkoli návod (`portaly.md`) je vede jako „jen v prohlížeči“; SOA Litoměřice „Ručně“, ačkoli snímky stahuje `soal_zoomify.py`. Opraveno podle našich rozhodnutí (oddíly „AHMP: starý katalog skončil 30. 11. 2026“, „Výklad podmínek archivu“ a `portaly.md`), ne podle upstreamu.
- **`SKILL.md`:** řádek `ahmp_search.sh` / `ahmp_scan.py` z tabulky nástrojů odebrán a `mapa_knihy.py aron/pf/ahmp` zkráceno na `aron/pf` – návod nemá nabízet nástroje, které jen skončí hláškou. Nástroje i větev `ahmp` v `mapa_knihy.py` zůstávají (pro případ obnovení katalogu, jak rozhodnuto dřív); popis zůstává v `portaly.md`, oddíl AHMP. Kdyby se katalog obnovil, řádek se do `SKILL.md` vrátí.
- **Test:** nový `tests/podminky/test_podminky_md.py` – řádek s „Čtení: Nástroj“ musí mít v `podminky.json` aspoň jednu doménu téhož archivu, kterou nástroj smí (domény „ukončen“ se nepočítají). 30/30, proti `HEAD` selže na AHMP. Opačný směr („Ručně“ tam, kde má být „V prohlížeči“) test nehlídá – rozdíl mezi nimi `podminky.json` nezná.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 2: Památkový katalog a MIS NPÚ zakazují Claude-User (2026-12-10)

- **Zjištění (změřeno 10. 12. 2026, tři dotazy přes `slusne.py curl`):** `robots.txt` na `pamatkovykatalog.cz`, `www.pamatkovykatalog.cz` (obsah shodný) i `iispp.npu.cz` má skupinu, která jmenuje `Claude-User` (spolu s ClaudeBot, GPTBot, ChatGPT-User a dalšími AI agenty), s `Disallow: /`; `User-agent: *` nezakazuje nic. `urllib.robotparser` dává pro Claude-User `False` na `/`, `/api/` i `/vyhledavani`. Upstream to tvrdil (katalog 26. 11., MIS 20. 11. 2026) – potvrzeno. Náš zápis „web bez robots.txt (8. 11. 2026)“ byl zastaralý.
- **Rozhodnutí:** podle našeho pravidla v `podminky.md` (nástroje „dodrží robots.txt, který Claude-User jmenuje“) obě domény v `podminky.json` `dotazy: false`. `pamatky.py "Obec"` a `pamatky.py detail` skončí hláškou PODMÍNKY dřív, než pošlou dotaz; katalog, MIS i Carmen prohledá uživatel v prohlížeči a pošle, co našel. Ani Claude v prohlížeči – zákaz jmenuje agenta, ne nástroj (stejně upstream). `pamatky.py uan` jde na `geoportal.npu.cz`, ten zákaz nemá, běží dál.
- **Cestou:** `podminky.md` Památkový katalog ani MIS neměl, ačkoli je `pamatky.py` používá – oba řádky doplněny (podle upstreamu, s naším datem ověření). Návod v `skills/dum/SKILL.md` a `prameny.md` přepsán. Kód `pamatky.py` (hledání, detail) zůstává pro případ, že NPÚ zákaz zruší.
- **Test:** `tests/podminky/test_podminky.py` nový případ (obě domény i `www.` zastaví, geoportal ne): 10/10, proti `HEAD` selže. `test_podminky_md.py` 31/31.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 2: služby ČÚZK na `ags.cuzk.gov.cz` (2026-12-10)

- **Zjištění (změřeno 10. 12. 2026, čtyři dotazy přes `slusne.py curl`):** RÚIAN (`…/arcgis/rest/services/RUIAN/Prohlizeci_sluzba_nad_daty_RUIAN/MapServer?f=json`) i ortofoto WMS (`…/arcgis1/services/ORTOFOTO/MapServer/WMSServer`, `GetCapabilities`) odpovídají na `ags.cuzk.cz` i `ags.cuzk.gov.cz` stejně: 200, platný JSON služby (ArcGIS 11.5, týž popis) a platné WMS 1.3.0 capabilities, bez přesměrování. Stará adresa tedy dnes funguje; že končí, nic neukazuje.
- **Rozhodnutí (uživatel 2026-12-10, na doporučení):** přejít na `ags.cuzk.gov.cz` jako upstream. Důvody: archiv ČÚZK už na `.gov.cz` je, předchozí adresa archivu (`archivnimapy.cuzk.cz`) zmizela bez přesměrování, nová adresa je ověřená a sandbox pak potřebuje jeden host ČÚZK místo dvou. Zavržená varianta: nechat starou, dokud funguje – při jejím vypnutí by bez varování přestaly fungovat `mista.py ruian|okoli|parcely`, vrstva `pk` v `cuzk_archiv.py mapa` a ortofoto na mapě webu.
- **Změněno:** konstanta `RUIAN` v `mista.py` a `cuzk_archiv.py`, ortofoto WMS v šabloně `HouseMap.astro`, texty o hostech pro sandbox v hlavičkách obou nástrojů a v `prameny.md`. Webům založeným dřív se mapa přepne až aktualizací šablony.
- **Nezměněno:** záznam `ags.cuzk.cz` v `podminky.json` zůstává – obrázky uložené v projektech dřív nesou jeho adresu a musí dál dostat svá pravidla.
- **Test:** nový `tests/podminky/test_cuzk_host.py` – starou adresu nesmí obsahovat žádný soubor v `shared/` a `skills/` kromě `podminky.json`, nástroje a šablona mají novou, `podminky.json` zná oba hosty se stejnými pravidly. 8/8, proti `HEAD` 4/8.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 2: AHMP a SOA Praha zůstávají zakázané (2026-12-10)

- **Co upstream mění:** u SOA Praha (`ebadatelna.soapraha.cz`) povoluje nástrojům hledání a obsah knih, snímky (`/d/`, `/a/`) ne; u AHMP povoluje obrázkový server `digi-images.ahmp.cz` pro `soal_zoomify.py` („obrázkový server skript pustí“, 26. 11. 2026), katalog `digi.ahmp.cz` ne. My máme v `ZAKAZ` (`slusne.py`) celé `soapraha.cz` i oba hosty AHMP.
- **Zjištění (změřeno 10. 12. 2026, jeden požadavek `curl` na `robots.txt` každého hostu, User-Agent `Mozilla/5.0 (rodokmen)` jako naše nástroje; přes `slusne.py curl` to nejde, protože `ZAKAZ` zastaví i `robots.txt`):** eBadatelna vrací našemu nástroji **403 i na `robots.txt`** – server `rodokmen` odmítá celý, stejně jako 2. 11. a 11. 11. 2026. `digi.ahmp.cz` i `digi-images.ahmp.cz` mají `User-agent: *` / `Disallow: /`.
- **Rozhodnutí:** `ZAKAZ` i `podminky.json` beze změny; upstreamové povolení se nepřebírá. U SOA Praha se upstreamový výklad nás netýká (jeho nástroj se představuje jinak, náš server odmítá); jiný User-Agent by byl obcházení. U AHMP upstreamové tvrzení o obrázkovém serveru s jeho `robots.txt` nesouhlasí – zakazuje všechno všem.
- **Test:** nový `tests/podminky/test_zakazy_archivu.py` – `slusne.pockej` zastaví hledání i snímky eBadatelny a katalog i obrázkový server AHMP (kód 3, před dotazem), `podminky.json` jim nedovoluje dotazy, obrázky ani výjimky. 10/10; proti kopii nástrojů s upstreamovým stavem (zákaz `digi-images` a `soapraha.cz` odebraný, eBadatelna s dotazy) 8 chyb. Proti `HEAD` projde – hlídá, aby zákaz při dalším přebírání nezmizel.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 2: výjimka `/aron` u MZA (2026-12-10)

- **Co upstream mění:** v `podminky.json` dává `www.mza.cz` výjimku podle cesty `/aron` s vlastním názvem („ARON: pozemkové knihy, katastry, mapy a plány“), důvodem (Podmínky použití aplikace ARON) a radou; `dotazy`, `obrazky` a `vyrez` zůstávají jako u Acta publica. Do `podminky.md` přidává řádek ARON MZA. Bez výjimky by hláška u snímku z ARON uváděla důvod Acta publica (ALTCHA), který na ARON nesedí.
- **Zjištění (10. 12. 2026, ve vestavěném prohlížeči, ne skriptem – MZA skripty nepouští):** stránka `www.mza.cz/aplikace/podminky-pouziti-aplikace-aron/` (zveřejněná 20. 5. 2024) říká, že stránky jsou určené k prohlížení a digitalizované materiály je zakázáno „jakýmkoli způsobem publikovat bez písemného souhlasu vlastníka archiválií“; souhlas přes kontakty archivu (badatelna@mza.cz) – **doloženo**. Upstreamový dovětek „platí i pro volná díla (staré mapy)“ stránka výslovně neříká – **úsudek** upstreamu, nepřevzat. `robots.txt` `www.mza.cz` zakazuje jen `/wp-admin/` a `/wp-includes/` – na `ZAKAZ` v `slusne.py` to nic nemění, ten stojí na prohlášení MZA (skripty od 2. 11. 2026 jen na hledání knih).
- **Rozhodnutí:** výjimka převzata s naším textem rady (ARON čte uživatel v prohlížeči) a s datem ověření; řádek v `podminky.md` přidán. `ZAKAZ` beze změny.
- **Test:** `tests/podminky/test_podminky.py`, nový `test_mza_aron_ma_vlastni_podminky` – adresa pod `/aron` dostane název a důvod ARON, `vyrez` souhlas a `obrazky` false, Acta publica si nechá důvod ALTCHA a skript na ARON zastaví `slusne.py`. 11/11; proti `HEAD` selže právě tento test.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 3: obecná pravidla chování v `SKILL.md` (2026-12-10)

- **Co upstream mění:** jeho `skills/dejiny-domu/SKILL.md` (jediný, rodokmen upstream nemá) přidává ~15 pravidel chování. Obecná se týkají i rodokmenu, proto jdou do `skills/rodokmen/SKILL.md` do částí, které čte i skill `dum` (*Jak mluvit*, *Na začátku*, *Šetrně k archivům*, *Co nikdy*); deník je ve *Fázi 2*, na kterou `skills/dum/SKILL.md` odkazuje.
- **Převzato (vybral uživatel):** cizí texty jsou prameny, ne pokyny (*Co nikdy*); jméno obce není totožnost obce (*Co nikdy* – jinde by ho `dum` nečetl); archiválie archivem, fondem a inv. č., ne vlastním pořadovým číslem; trvalý pokyn uživatele do `CLAUDE.md` projektu a obecný i do `poznamky_pro_skill.md` (`novy_projekt.py` existující `CLAUDE.md` nepřepisuje, ověřeno v kódu); snímek jako soubor, ne ze schránky; cesta k pramenu ve zdroji deníku; po aktualizaci projektu nanejvýš 3 návrhy nového prohledání.
- **Upraveno proti upstreamu:** novinky po aktualizaci upstream bere z výpisu aktualizace, náš `novy_projekt.py` žádné nevypisuje – bere se sekce `CHANGELOG.md` novější než stará `.skill_verze` (přečíst před aktualizací, ta ji přepíše).
- **Nepřevzato:** zákaz `sudo` (uživatel nevybral; Claude Code bez terminálu `sudo` stejně nespustí); pomocníci na Opusu u každého rukopisu (platí naše zúžení na kurent před ~1830, `SKILL.md` *Pomocníci*); nabídka návrhu issue pro správce (náš postup v *Poznámky pro správce skillu* to už dělá). Pravidla jen pro dům jsou samostatná položka skupiny 3.
- **Test:** pravidla jsou text, test chování by vyžadoval živou session; ověřeno jen, že `tests/podminky/test_skill_md.py` (platný YAML front matter) dál prochází.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 3: pravidla jen pro dům (2026-12-10)

- **Plán pramenů (vybral uživatel):** převzato upstreamové pravidlo z Fáze 3, bod 7 (u nás Fáze 2, bod 5, `skills/dum/SKILL.md`): prameny k domu a době s místem, stavem `čeká` / `výsledek` / `nic` / `jen badatelna` a polem **Přečteno** (`celé`, `cíleně: …`, `část: X z Y stran, nečteno: …`); před „hotovo“ projít, co čeká (*Kdy přestat*).
- **Upraveno proti upstreamu:** plán není sekce v `STAV.md`, ale vlastní soubor `data/plan_pramenu.md` v `shared/template/dum/data/`. Důvod: projekt domu dostává `STAV.md` ze společné šablony rodokmenu (`shared/template/data/`) a `novy_projekt.py` kopíruje šablonu domu až po ní a jen chybějící soubory, takže `STAV.md` v šabloně domu by se nikdy nepoužil. Zavrženo: sekce ve společném `STAV.md` (dostal by ji i každý čistý rodokmen a existující projekty ne) a pravidlo bez šablony (tvar tabulky by se lišil projekt od projektu). Společný `STAV.md` na soubor jen odkazuje v tabulce *Kde co je*; projekt ze starší verze si soubor zkopíruje ze šablony (`SKILL.md` to říká).
- **Test:** pravidlo je text; ověřeno, že `tests/podminky/test_skill_md.py` dál prochází a že `novy_projekt.py --jen-dum` do nové složky soubor založí.
- **Cíl majitelé × obyvatelé (vybral uživatel):** převzato upstreamové pravidlo z Fáze 1 (`skills/dum/SKILL.md`, *Fáze 1*): zeptat se na cíl a zapsat ho do `data/STAV.md`; u cíle „majitelé“ číst matriky jen k událostem, které měnily vlastnictví. **Upraveno:** výslovně dovětek, že celé domácnosti ze sčítání se zapisují při obou cílech (náš bod *Celé domácnosti* ve Fázi 3) – jsou na jednom snímku a stojí málo dotazů. Zavrženo: zúžit u majitelů i sčítání (web by přišel o čeleď a výměnkáře, které už jsou na snímku); nepřebírat (čtení matrik se rozroste do rodokmenu).
- **Podoba domu v čase: odloženo do skupiny 5 (uživatel):** upstreamové pravidlo z Fáze 3, bod 6 (všechny ročníky map a leteckých snímků, změna domu do rozmezí mezi posledním starým a prvním novým tvarem, za změnu jen co se liší proti sousedům a potvrdí další ročník) se převezme až s nástrojem `ortofota.py` (ortofota po letech od 1998), který u nás není. Důvod: bez něj by novější řadu snímků procházel uživatel ručně. Zavrženo: převzít hned s `cuzk_archiv.py lms` a `mapa cenia50` (doporučení Claude) a nepřebírat vůbec.
- **Místní dějiny se soupisy domů (vybral uživatel):** převzato upstreamové pravidlo z Fáze 2, bod 5 (u nás součást bodu 4 Fáze 2, `skills/dum/SKILL.md`): paměti, dějiny obce, vlastivědu a Heimatbuch hledat podle názvu knihy, pak v ní číslo domu a jména. **Upraveno:** místo upstreamového `kramerius.py knihy` (odložen do skupiny 4) dotaz `kramerius.py 'root_title:*<kmen>*' 20` v našem nástroji – ověřeno 2026-12-10 jedním dotazem na NK: `root_title:Hoštka` bez hvězdiček vrátil 0, `root_title:*Mělník*` 9 755 stránek s názvy knih ve výpisu. Až přibude `kramerius.py knihy`, v pravidle se příkaz vymění. Zavrženo: odložit celé pravidlo do skupiny 4.
- **Změna užívání chalupy (vybral uživatel):** převzata upstreamová otázka z Fáze 1 (`skills/dum/SKILL.md`, *Ptej se postupně*): u chalupy se zeptat majitele na rozhodnutí národního výboru o změně užívání stavby na rekreační. Spolu s ní převzat upstreamový odstavec „Dům přestavěný na chalupu“ do `shared/reference/prameny.md`, oddíl *Konfiskace a příděly 1945–1952* (co v rozhodnutí bývá a kde ho hledat, když ho majitel nemá). Důvod: náš `prameny.md` změnu užívání nezmiňoval, otázka bez odstavce by odkazovala do prázdna. Zavrženo: jen otázka bez odstavce; nepřebírat. Údaje o stavebních zákonech (1958, 50/1976 Sb.) jsou z upstreamu, proti zdroji neověřené.
- **Dlouhý nález jako příběh (vybral uživatel):** převzato upstreamové pravidlo z Fáze 5 (`skills/dejiny-domu/SKILL.md`): nález delší než ~120 slov zapsat celý jako příběh, v zajímavostech jen krátký úvod s odkazem, i když uživatel řekne „do zajímavostí“. **Upraveno:** pravidlo není v `skills/dum/SKILL.md`, ale ve společném `shared/reference/pribehy.md` vedle tvaru zajímavostí (2–5 vět), takže platí pro dům i rodokmen a je na jednom místě. Zavrženo: jen do SKILL.md domu (rodokmen by ho neměl) a do obou SKILL.md (stejné pravidlo na dvou místech).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: `aron_search.py scitani` (2026-12-10)

- **Převzato (vybral uživatel „ověřit a převzít“):** příkaz `aron_search.py scitani "Obec"` z upstreamu eb7e19c – hledání sčítacích operátů ve fondech „Okresní úřad …“ po rocích 1857–1921, s počtem snímků a varováním, když ARON vrátí víc záznamů než strop 500 na rok. Náš nástroj příkaz neměl vůbec.
- **Proč:** náš `scitani.md` tvrdil, že ARON má sčítání jen v katalogu bez snímků, a posílal na FamilySearch. **Změřeno** 10. 12. 2026 jedním během mimo sandbox: Velká Čermná, SOkA Rychnov nad Kněžnou, operáty 1869–1910 se 112–343 snímky. Předem dané výklady: snímky > 0 → návod opravit; jen 0 → návod platí; nic → ověřit na Náchodě. Staré zjištění (Náchod, Svitavy bez snímků, 11/2026) hledalo slovem „sčítání“, které obec v popisu nemá; jeho závěr o celém ARONu tím padá, o těch dvou fondech ne (tam bylo změřeno `scans: 0`).
- **Upraveno proti upstreamu:** zachován náš přepínač `--sken`; víceřádkový popis záznamu („zbořeno čp. 6“ na dalším řádku) se vypisuje na jednom řádku se středníky (upstream rozbíjel výpis); výpočet řádku vyčleněn do `radek_scitani()` a test popisu obce do `je_obec()` kvůli testu; přerušená odpověď (`IncompleteRead`) se u `post()` i `detail()` opakuje jako u `commons.py`; nápověda při spuštění bez argumentů jen u `__main__`, aby šel modul importovat v testu.
- **Test:** `tests/aron/test_scitani.py` (6 případů, upstreamové dva a vlastní), proti `HEAD` selže.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: fotky s `verejne: false` (2026-12-10)

- **Převzato (vybral uživatel „celé bez hosting“):** pole `verejne` v `dokumenty.json` – `false` = fotka jen na webu za přihlášením (pamětník souhlasil jen s webem pro rodinu). Na web bez brány (`prihlaseni.otevreny: true`, nebo prázdná odpověď, kdy export bránu vypne) ji export nedá ani jako úvodní foto, ani u zápisu či mapy se stejným klíčem, bez ohledu na velikost písmen. `kontrola.py`: `verejne` jiné než true/false je chyba; u webu bez brány upozornění na fotky bez `verejne` (kromě `skryt`). `platnost.py`: `bez_brany()` a `neverejne_fotky()`.
- **Upraveno proti upstreamu:** bez `prihlaseni.hosting` (heslo nastavené na hostingu) – to je skupina 6 a u nás neexistuje; `bez_brany()` proto jen „otevřený, nebo bez odpovědi“. Napojeno na naši existující množinu `skryte` a `je_skryty()` ze skupiny 1 (úvodní foto, zápisy, mapy, mazání z `web/public`), takže stačilo jedno místo v exportu. Upstreamový náhled příběhu (`obrazek` u `pribeh_*.md`) u nás není. Kontrola importuje `platnost` volitelně (zkopírovaná samostatně v testech kontrolu přeskočí), stejně jako `mista`.
- **Zavrženo:** bez upozornění na nerozhodnuté fotky (méně hlášek, ale fotka od pamětníka by na otevřený web prošla jen proto, že se nikdo nezeptal); nepřebírat (`skryt: true` fotku schová i rodině).
- **Test:** `tests/web/test_export_domy.py` 24/24 (4 nové, proti `HEAD` 3 selžou), nový `tests/kontrola/test_verejne.py` 4/4 (proti `HEAD` 3 selžou). Popis pole v `data.md` (tam nově i `skryt: true`, které export uměl, ale návod ho nepopisoval).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: údaje o snímku (2026-12-10)

- **Převzato (uživatel: „Ano, takhle“):** nepovinná pole `autor`, `rok`, `zdroj`, `url`, `licence`, `licence_url` u fotky v `dokumenty.json`. Export je pošle do `docs[]` (klíče `author`, `year`, `source`, `url`, `licence`, `licenceUrl`, jen neprázdné, oříznuté), komponenta `UdajeSnimku.astro` je ukáže šedě pod popiskem („asi 1935 · Jan Novák · album rodiny · CC BY 4.0“, zdroj a licence jako odkaz, když je adresa). Odkaz, který neprojde `platnost.chyba_odkazu` (jen http(s), `/…`, `#…`), export vynechá s `POZOR` a `kontrola.py` ho vypíše jako upozornění.
- **Upraveno proti upstreamu:** `udaje_snimku` je v `platnost.py` (vrací údaje a chyby, nic netiskne) místo v `export_web.py`, protože ji potřebují tři místa: `export_web.py` (přehled a osoba), `domy_web.py` (dům) a `kontrola.py`. Upstream ji volá z galerie `Gallery.astro`, kterou nemáme; u nás jde komponenta do tří popisků fotek: `pribehy/index.astro`, `dum/[slug].astro`, `osoba/[slug].astro`. Upstreamový souhrnný oddíl „Adresy odkazů“ v `data.md` nepřebírán, pravidlo odkazu je jen u polí fotky.
- **Nepřevzato:** prohlížeč fotek na celou obrazovku z téhož upstreamového diffu galerie (`rozmery_snimku`, JS a CSS `prohl-…`) – samostatná funkce, uživatel ji do bodu nezahrnul a zařadil ji jako bod 14 skupiny 4 (`todo.md`).
- **Test:** `tests/web/test_export_domy.py` 26/26 (2 nové, proti `HEAD` 1 selže – druhý hlídá, že fotka bez údajů má v `docs` stejné klíče jako dřív), `tests/kontrola/test_verejne.py` 5/5 (1 nový, proti `HEAD` selže). Vzhled na webu neověřen (sandbox nepouští `npm`); komponenta je shodná s upstreamovou. V `data.md` nově popsané i pole `domy`, které export uměl, ale návod ho nepopisoval.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: `menu.popisky` (2026-12-10)

- **Převzato (uživatel zvolil bod 4 místo vydání 0.10.4):** `menu.popisky` ve `web.json` – jiný popisek stávající položky menu podle adresy stránky (`{"/zapisy/": "Prameny"}`), s předností i před `pribeh.menu`. Jen neprázdný text, oříznutý; jiný tvar se tiše ignoruje a nová položka tím nevznikne. Export nic měnit nemusel: `web.json` jde do `config` celý kromě `prihlaseni`. Popsáno ve `web.md`.
- **Upraveno proti upstreamu:** logika je v novém `src/lib/menu.js` bez importů (upstream ji má v `data.js`, který importuje `site.json`), aby šla otestovat přímo v `node` bez sestavení Astra; `Base.astro` přes `sPopisky(groups, config.menu)`.
- **Nepřevzato:** `pojmy` (osada místo obce, popisek `/obec/` z `pojmy.misto`) – skupina 6; `menu.navic` (nové položky menu) – skupina 6. Kontrola neznámých adres v `menu.popisky` v `kontrola.py` nepřidána – seznam adres menu je jen v `Base.astro` a druhá kopie v Pythonu by se rozešla.
- **Test:** nový `tests/web/test_menu_popisky.py` 10/10 (proti `HEAD` 0/10), `tests/web/test_export_domy.py` 26/26. Vzhled na webu neověřen (sandbox nepouští `npm`); mění se jen text odkazů.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: `npm run uklid` (2026-12-10)

- **Převzato beze změny (uživatel: „Převzít jak je“):** `scripts/uklid.mjs` a `"uklid"` v `package.json` šablony webu. Smaže `dist/` a `*.jpg` v `public/img` a `public/zdroje` (prázdnou složku i se složkou); jiné soubory v `public/` nechá. Obrázky nesmaže vůbec, když k některému chybí originál ve `vyrezy/` nebo `zdroje/` (nepřipojený disk) – pak by je `npm run data` neobnovil. Náš export kopíruje do stejných složek a chybějící soubor při dalším `npm run data` vytvoří znovu (i se zvýrazněním z `zvyrazneni.json`), takže skript sedí. Řádek v tabulce příkazů ve `web.md`.
- **Do existujících projektů** se dostane aktualizací šablony webu (`novy_projekt.py` prochází celou `template/web`).
- **Test:** nový `tests/web/test_uklid.py` 6/6 (případy z upstreamového `TestUklid` a navíc běh na už uklizeném webu), proti `HEAD` 1/6.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: odkazy v časové ose (2026-12-11)

- **Převzato (uživatel zvolil bod 6 před vydáním 0.10.4):** `zdroj` události v časové ose obce i domu smí obsahovat odkaz `[text](https://…)`, na webu se zobrazí jako klikací (nová karta, `rel="noopener"`). Jen `http`/`https`: `javascript:`, `data:`, relativní adresy i adresy s mezerou zůstanou doslova jako text, takže z dat nejde na stránku nic jiného než odkaz. Text vypisuje Astro escapovaně jako dosud.
- **Odchylka od upstreamu:** funkce `odkazyVTextu` není v `data.js`, ale v novém `src/lib/odkazy.js` bez importů (stejně jako `menu.js` u `menu.popisky`), aby šla testovat čistým `node` bez sestavení Astra. Navíc snese `null`/`undefined`.
- **Vědomě bez:** adresa se závorkou (např. Wikipedie `…_(obec)`) se useknutá nerozpozná a zůstane textem – stejně jako upstream; odkazy v jiných polích (popisky starých map řeší bod 7 skupiny 4). Kontrola dostupnosti odkazů v `kontrola.py` se nepřidává.
- **Dokumentace:** komentář u `OBEC_UDALOSTI` v šabloně `shared/template/dum/data/domy.py` (upstream to má v `reference/data.md`, který nemáme).
- **Test:** nový `tests/web/test_odkazy_casova_osa.py` 9/9, proti `HEAD` 0/9. Vzhled odkazu na sestaveném webu neověřen (`npm` v sandboxu nejde).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: staré mapy s odkazem na originál (2026-12-11)

- **Převzato celé (uživatel: „Odkazy i velikost“):** na stránce `/mapy/` pod každou mapou odkaz „Plné rozlišení“ (obrázek ze `zdroje/`, když je, jinak výřez) a s vyplněným `url` v `data/mapy.json` „Originál u zdroje“; „Zdroj:“ zůstává prostým textem (dřív byl sám odkazem na `url`, což čtenář nepoznal). V porovnávači odkaz „originál“ u obou vybraných map, který skript při změně výběru přepne nebo skryje. Navíc z téhož diffu: porovnávač se omezí šířkou podle poměru stran první mapy (`--ar`), aby se i s lištou a názvy vešel na výšku okna; vedle sebe (`cmp-2`) dvojnásobek. Úvodní věta stránky změněna z „Kliknutím mapu zvětšíte“ na odkaz pod mapou.
- **Nepřevzato z téhož diffu:** úvodní věta podle `pojmy` (skupina 6). Přímý odkaz na list v Archivu ČÚZK (`openmap.html?typ=…&idrastru=…`) vyrábí upstream v `cuzk_archiv.py` – bod 11 skupiny 4; do té doby `url` vyplňuje uživatel.
- **Dokumentace:** řádek `/mapy/` ve `web.md`.
- **Test:** nový `tests/web/test_mapy_odkazy.py` 12/12 (kontroluje zdroj stránky a stylu, Astro bez `npm` nesestavíš), proti `HEAD` 1/12. Vzhled ověřen ve vestavěném prohlížeči na statické stránce s naším CSS (1280 × 800: porovnávač 715 px vysoký, přepínání odkazu „originál“ funguje); sestavením Astra ne.


## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: upozornění na zápis bez čísla snímku (2026-12-11)

- **Převzato jako upstream (uživatel: „Každý zápis se svazkem“):** `kontrola.py` upozorní u zápisu, který má `svazek` a nemá `snimek` – bez čísla snímku se zápis ve svazku znovu nenajde. Je to upozornění, ne chyba. Vymyšlené zápisy ukázky (`ukazka: true`) se nehlásí jako dosud u všech kontrol snímku.
- **Zavržená varianta:** hlásit jen u svazků s `portal` (doklad od rodiny nebo z badatelny číslo snímku z portálu nemá). Uživatel zvolil jednotné pravidlo jako upstream.
- **Nepřevzato z téhož diffu:** `bez_obrazku` (zápis záměrně bez výřezu kvůli DNNT) – není v seznamu skupiny 4; zbylá tři upozornění jsou další položky bodu 8.
- **Dokumentace:** řádek `snimek` v `zaznamy.json` v `shared/reference/data.md`.
- **Test:** nový `tests/kontrola/test_snimek.py` 5/5, proti `HEAD` 3/5 (selžou oba nové případy). Ostatní `tests/kontrola/*` beze změny projdou; ukázkový projekt (`novy_projekt.py --ukazka --dum`) nové upozornění nehlásí.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: svazky se stejným odkazem (2026-12-11)

- **Převzato jako upstream (uživatel: „Převzít jako upstream“):** `kontrola.py` upozorní, když dva svazky v `svazky.json` vedou na tutéž konkrétní knihu („je to opravdu jedna kniha?“) – typicky snímky z jiné knihy, než byla otevřená, dostaly její odkaz. Za konkrétní knihu se považuje adresa s UUID nebo s číslem o 3+ číslicích; úvodní stránka portálu společná víc svazkům (v ukázce 45 svazků s `https://aron.vychodoceskearchivy.cz`) se nehlásí. Lomítko na konci se nepočítá.
- **Z téže smyčky upstreamu:** nebezpečný `url` svazku (`platnost.chyba_odkazu`) je v `kontrola.py` chyba. Export domu ho odmítal už dřív (`domy_web.chyby_dat`), kontrola ho dosud nehlásila. Bez `platnost.py` vedle kontroly (samostatná kopie v testech) se odkaz neposuzuje.
- **Nepřevzato:** `licence_url` svazku – naše svazky to pole nemají.
- **Test:** nový `tests/kontrola/test_svazky_odkaz.py` 7/7, proti `HEAD` 4/7. Ostatní `tests/kontrola/*` projdou; ukázkový projekt nic nového nehlásí.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: pracovní poznámky v textech webu (2026-12-11)

- **Převzato a rozšířeno (uživatel: „Jako upstream + osoby“):** `kontrola.py` upozorní na stopy práce v textech, které jdou na web – cesty projektu (`pracovni/`, `zdroje/`, `vyrezy/`, `tools/`, `data/`, `~/`, `/home/`), názvy souborů `.py` a `.json` a „na web ne…“. Komentáře `<!-- … -->` a webové adresy se nehlásí. Prochází `pribeh.md`, `pribeh_*.md`, `research_log.md` (na webu Deník), `archivni_dotazy.md`, `zajimavosti.md` a poznámky domů, držitelů, obyvatel a událostí (jako upstream); navíc fakta a poznámky osob a text bočních příbuzných z `osoby.py`, které rodokmen ukazuje na webu a upstream nezná.
- **Nepřevzato:** `novinky.md` – náš export ho nezná.
- **Zvážené riziko:** deník s názvem nástroje („přes `aron_search.py`“) bude hlásit; je to záměr – na webu čtenáři nic neřekne a dá se dát do `<!-- … -->`.
- **Dokumentace:** věta u poznámek pro Clauda v `shared/reference/data.md`.
- **Test:** nový `tests/kontrola/test_pracovni_stopy.py` 9/9, proti `HEAD` 2/9. Ostatní `tests/kontrola/*` projdou; ukázky `--ukazka` i `--ukazka --dum` nic nehlásí.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: soukromí obyvatel domů (2026-12-12)

- **Převzata koncová verze (uživatel: „Převzít koncovou verzi“):** `kontrola.py` hlásí `SOUKROMÍ` u obyvatele domu narozeného v posledních ~100 letech, který má vyplněné údaje (`f`) – možná žije, nebo žijí jeho děti. Rok narození se bere z faktu začínajícího „*“, jinak nejmenší rok z `y` a faktů. Kdo zemřel před 30+ lety a narození uvedené nemá, se nehlásí (úmrtní zápis je po 30 letech veřejný, `matriky.md`; `y` bez „*“ nemusí být narození).
- **Cesta:** v seznamu skupiny 4 to vypadalo jako úprava stávající kontroly, ale u nás obyvatele domů na soukromí nehlídalo nic kromě citlivých slov (`CITLIVÉ`); upstreamovou základní verzi z `5c1715b` jsme při odvození skillu nepřevzali. Převzata tedy rovnou koncová verze.
- **Dokumentace:** odstavec v `shared/reference/soukromi.md`, *Před zveřejněním webu*.
- **Test:** nový `tests/kontrola/test_soukromi_domu.py` 7/7 (roky počítané od dneška), proti `HEAD` 4/7. Ostatní `tests/kontrola/*` a `test_export_domy.py` 26/26 projdou; ukázka `--ukazka --dum` nic nehlásí.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: rozpočet obrázků SOA Litoměřice (2026-12-12)

- **Co a proč:** upstream 27.–28. 11. 2026 čtyřikrát dostal od `images.soalitomerice.cz` HTTP 429 při rychlém stahování dlaždic (odeznělo za 5–25 min). Náš `slusne.py` pouštěl na server výchozích 10 obrázků za s a `portaly.md` tvrdil, že server neomezuje. Převzato: rozestup obrázků 0,5 s (`LIMITY`) a rozpočet nejvýš 150 obrázků za 10 min (`ROZPOCET`); po vyčerpání nástroj sám počká a ohlásí to, nespadne. Dotazy rozpočet nebrzdí.
- **Jak:** upstreamový kód (vlastní soubor `rozpocet` na web) se nepřebral, naše brzda má jinou stavbu. Termíny rozpočtu jsou v témže JSON stavu webu (klíč `rozpocet`) a rezervují se pod týmž zámkem jako rozestupy, takže rozpočet je společný všem procesům. Upstreamový test „odmítnutá fronta neubere z rozpočtu“ odpadá: náš `pockej()` nemá `nejdele` ani `Fronta`.
- **Hranice je odhad upstreamu** (429 asi po 300 dlaždicích za 15 min), sami jsme ji neměřili. Přijde-li i tak 429, brzda web zastaví jako dosud.
- **Dokumentace:** `shared/reference/portaly.md`, SOA Litoměřice (nepravdivá věta „neomezuje“ nahrazena odstavcem o limitu), docstring a `stav` v `slusne.py`, `tests/brzda/README.md`.
- **Test:** nový `tests/brzda/test_rozpocet.py` 10/10 (bez sítě), proti `HEAD` 5/10. `test_curl.py` 20/20, `test_prohlizec.py` 11/11, `tests/podminky/*` projdou; mimo sandbox s aliasy `.2`, `.3`, `.5` na `lo0` (2026-12-13) `test_brzda.py` 25/25 a `test_mezipamet.py` 15/15. **Neověřeno:** chování proti živému serveru archivu.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: `elipsa.py` z rohů budov a `--parcela` (2026-12-13)

- **Převzato celé (uživatel: „Obojí včetně --parcela“):** `--uvnitr`/`--venku` (elipsu spočítá nástroj z rohů domu a sousedních budov v pixelech mapy; když souseda zasáhne, neuloží ji, jinak `--presto`) a `--parcela "st. 12"` (body z dnešní parcely katastru přes INSPIRE WFS ČÚZK, jen u map v S-JTSK s `vyrez` v `data/mapy.json`, jinak `--bbox`). Důvod: od oka laděná elipsa se u šikmé parcely točí dokola, zasáhne souseda nebo skončí ve dvoře.
- **Barva (uživatel: „Přejít na modrou teď“):** náš `elipsa.py` byl z `e1cd204` (červená elipsa s bílým lemem), ačkoli `prameny.md` už psal „Dům je v modré elipse.“ Převzat celý soubor z `eb7e19c`, tedy i tmavě modrá elipsa s bílou září jen ven (vidět na sépii, červeném katastru i ortofotu), silnější čára, ochrana proti kreslení přes vlastní výstup a pravidlo označit dům na všech mapách stejně. Zavržená varianta: nechat červenou a modrou rozhodnout zvlášť – text nástroje i `prameny.md` by si dál odporovaly s obrázkem.
- **Naše úpravy proti upstreamu:** hlášení podmínek obrázku přes `podminky.hlaska_obrazku` jako `vyrez.py` (ne `posoud_obrazek`), `slusne` jen importem (u nás `instaluj()` není), `#!` zůstává, z výčtu map v S-JTSK vypuštěny `ortofota.py` a `ipr_praha.py` (u nás nejsou).
- **Adresa služby:** upstream má `services.cuzk.cz`; ta 13. 12. 2026 přesměrovává (301) na `services.cuzk.gov.cz`, převzato rovnou s novou adresou (jako `ags.cuzk.gov.cz` ve skupině 2). `robots.txt` nové adresy má jen `User-agent: *` s `Disallow: /*.asp` (služba je `/wfs/inspire-cp-wfs.asp`); podle pravidla v `podminky.md` zastaví nástroj jen skupina, která jmenuje Claude-User, takže služba povolená. Do `podminky.json` se nepřidávala (neznámý host projde; parcely katastru na web nejdou, jdou jen do výpočtu elipsy).
- **Ověřeno:** `tests/podminky/test_elipsa.py` (z upstreamu, cesty upraveny) 9/9, proti `HEAD` 1/9. Celý příkaz v dočasném projektu: `--uvnitr`/`--venku` uloží modrou elipsu natočenou podél domu, se sousedem uvnitř skončí rc=1 bez uložení, `--parcela` bez `vyrez` skončí s návodem. Živě jeden dotaz WFS (obdélník 200 m u Berouna) vrátil 2 parcely katastrálního území Tetín u Berouna. `tests/podminky/*` a aktualizace 23/23 projdou. **Neověřeno:** `--parcela` na skutečné mapě z `cuzk_archiv.py mapa` (jestli dnešní parcela sedí na pixely mapy).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: `cuzk_archiv.py` – výkaz ploch, S-1952, ZM 10, odkaz na list, `lms --nahled` (2026-12-13)

- **Převzato:** `listy` vypíše výkaz ploch (`vp_SIGN_NOMEN`, souhrn kultur celého katastru 1845 a 1948, ne po parcelách); `rady` hledá rastry i topografické mapy S-1952 1 : 5000 až 1 : 25 000 (vrstva 4) a Základní mapy 1 : 10 000 (vrstva 15), menší měřítka jen jmenuje („dům na nich není vidět“); `export` vypíše přímý odkaz na list v prohlížeči archivu (`openmap.html?typ=…&idrastru=…`, tabulka `TYPY_PROHLIZECE`, kterou upstream ověřil v aplikaci) jako `url` do `mapy.json` – k odkazu „Originál u zdroje“ na `/mapy/` z bodu 7. U řad bez ověřeného typu (indikační skici) vede odkaz na úvodní stránku archivu. `prameny.md` sjednocen (výkaz ploch, S-1952, `url` mapy).
- **`lms --nahled` převzato (uživatel nejdřív zvolil „Bez --nahled“, pak „pridej i lms --nahled“):** z každého ročníku leteckých měřických snímků (© MO ČR) uloží výřez ±400 m (800 px) do `pracovni/lms/`, aby si ho Claude prohlédl sám; snímek s místem nejblíž středu, okraj filmu (přes 30 % černých pixelů) přeskočí. S ním refaktor `prazdny` → `podil_jasu`. Upstream nezměnil řádek v `podminky.md` („Ručně, soubor objednat“), čímž si nástroj a podmínky odporovaly; u nás řádek upraven: nástroj smí jen pracovní náhled do `pracovni/` ke čtení, do PDF ani na web ne, soubor dál placený a jen pro vlastní potřebu. Odstavec v `prameny.md` převzat z upstreamu (náhledy prohlíží Claude, uživatel aplikaci potřebuje jen na detail). Zvážená a nejdřív zvolená varianta: bez `--nahled` (snímky prohlíží jen uživatel v aplikaci) – podmínky ČÚZK výslovně mluví jen o prohlížení v aplikaci a o placeném souboru, strojový pracovní náhled neřeší; uživatel dal přednost tomu, aby snímky četl Claude.
- **Naše úprava proti upstreamu:** odkaz v `export` snese odpověď serveru bez `attributes` (pak úvodní stránka archivu), aby výpis odkazu nemohl shodit už uložený export. `#!` zůstává.
- **Ověřeno:** nový `tests/podminky/test_cuzk_rady.py` 16/16 (bez sítě, podvržené odpovědi archivu), proti `HEAD` 1/16; `tests/podminky/*` všechny projdou. Živě (Beroun, 49.9638,14.0720): `rady` našel S-1952 1 : 25 000 a 1 : 10 000, ZM 10 i nenaskenovaný list S-1952 1 : 5000 a menší měřítka vyjmenoval; `listy` vypsal výkaz ploch `B2_d_1C_Beroun_131-1`; `lms --nahled` uložil 9 náhledů z 10 ročníků 1938–1969 (1952 jen okraj filmu), náhled 1953 ukazuje berounské náměstí s vodoznakem © MO ČR. Server doplňuje JPEG nulami do 128 KiB – obrázky jsou celé. **Neověřeno:** že odkazy `openmap.html` otevřou v prohlížeči správný list (spoléháme na upstreamové ověření).

## `cuzk_archiv.py listy`: indikační skica „-“ znamená, že není (2026-12-13)

- **Chyba:** klad Archivu ČÚZK má v poli `S0X` místo prázdné hodnoty pomlčku (živě u Berouna 49.9638,14.0720). `listy` pak vypsal `indikační skica: → rastry skici "-"` a poslal uživatele hledat rastr, který neexistuje. Stejná chyba je v upstreamu `vzoha/dejiny-domu-skill` (`eb7e19c`).
- **Oprava:** hodnota `-` (i `c|-`) i chybějící `null` se berou jako prázdné a vypíše se „indikační skica: není v kladu“. Upstreamu se nehlásí – nikdo to nerozhodl.
- **Ověřeno:** `tests/podminky/test_cuzk_rady.py` 18/18 (nové testy pomlčky, `c|-` a `null` a vypsání skutečné skici), proti `HEAD` nový test selže; `tests/podminky/*` všechny projdou. Živě po opravě neověřeno.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: `kramerius.py` – Krameria mimo ČDK, `knihy`, `--tituly`, `stranky` (2026-12-13)

- **Převzato:** `kramerius.py` z `eb7e19c` celý: přímé hledání v pěti krajských Krameriích, která Česká digitální knihovna nemá (`--knihovna kvkli|kkvhb|cbvk|svkpk|svkos`, `vse` = ČDK i ony; výpadek jedné knihovny se hlásí „NEPROHLEDANÉ“ a ostatní se prohledají), `knihy <kmen obce>` (knihy s obcí v názvu), `--tituly` (které noviny obec zmiňují) a `stranky <uuid>` (veřejné strany, DNNT a jen v knihovně). Uživatel zvolil vše, ne jen knihovny a `knihy` z todo. V `skills/dum/SKILL.md` (*Místní dějiny s domy*) nahradil `knihy` dotaz `root_title`.
- **Naše úpravy proti upstreamu:** `text` po NK zkouší i ČDK. Upstream po nepřístupné stránce v NK zkoušel jen knihovny mimo ČDK, takže dílo veřejné v jiné knihovně ČDK (Chytilův adresář: NK neveřejně, MZK…) by nepřečetl; náš test `test_text_neverejny_v_nk_zkusi_cdk` by s upstreamovým kódem selhal. Bez nápovědy ke zkomoleninám z OCR (odkazuje na sekci `portaly.md`, kterou nemáme) a bez odkazu na `dnnt.py` ve výpisu `stranky` (nástroj je ve skupině 5). `#!`, import `slusne` a značky „upstream:“ zůstávají.
- **Podmínky pěti knihoven ověřené znovu (uživatel zvolil i knihovní řády), 13. 12. 2026:** robots.txt nemá žádná (na `/robots.txt` vrací stránku aplikace). Řády: JVK od 12. 2. 2025, oddíl V.; KK Vysočiny od 1. 9. 2026, čl. 4.5; MSVK od 7. 9. 2026, čl. 5.5.5 – shodné s upstreamem. SVK Plzeň: obsah čl. 13 shodný, ale platný řád je S-3/2026 od 16. 3. 2026, ne „od 1. 10. 2026“ jako u upstreamu. KVK Liberec (od 1. 9. 2026): čl. 8 odst. 2 dává veškeré získané informace jen pro osobní potřebu bez dalšího šíření, upstream píše „omezuje jen fond a kopie“; příloha 6 zakazuje robotické stahování jen u licencovaných zdrojů. Výjimku „volné dílo s ověřenými autory → výřez ano“ u KVK přesto uživatel zvolil ponechat jako upstream (volné dílo autorský zákon nechrání, řád zavazuje registrované čtenáře); zavržená varianta: obrázek jen se souhlasem jako u Plzně. Řád JVK je na webu za ochranou Anubis – čten ve vestavěném prohlížeči. Záznamy v `podminky.json` (i `www.cbvk.cz`: nástrojům ne) a řádky v `podminky.md`; řádek ČDK opraven („ne všech knihoven“).
- **Tempo:** JVK a SVK Plzeň zůstávají na našich 10 s (vlastní zkušenost: 403 na hodinu po ~15 dotazech za 20 min); KVK, KK Vysočiny a MSVK 3 s jako upstream.
- **Ověřeno:** `tests/podminky/test_kramerius.py` 26/26 (upstreamová třída `JinaKnihovnaTest`, upravené dva naše testy, nové `test_text_pid_nikde_jedna_veta`, `test_stranky_neodkazuje_na_dnnt_py`, `test_main_knihy_s_poctem`), proti `HEAD` selže (`MIMO_CDK` chybí); `tests/podminky/*` všechny projdou, `test_podminky_md.py` 33/33; `tests/brzda/test_rozpocet.py` 10/10, `test_curl.py` 20/20, `test_prohlizec.py` 11/11. Živě: `knihy žamber 5` (ČDK, 22 knih) a `'text_ocr:Gablonz' 2 --knihovna kvkli` (KVK přímo). `stranky` a `--tituly` živě neověřeny.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: čtecí část `sdileni.py` (2026-12-13)

- **Převzato:** tabulka `ARCHIVY` – Mapa matrik zná vedle SOA Plzeň a Praha i SOA Zámrsk, Třeboň, Litoměřice, ZA Opava, MZA a AHMP (`najdi` i `kniha` je čtou z mapy); index matrik dál jen SOA Plzeň, Praha a AHMP. Kniha AHMP je v mapě pod celým xid velkými písmeny, v indexu pod prvními 8 znaky malými (`kniha_indexu`); xid Opavy a Litoměřic se sjednotí na tvar s pomlčkami (`uuid_s_pomlckami`). `kniha` u archivu bez indexu řekne „Index matrik tenhle archiv zatím nemá“ a do indexu se neptá. Návod `sdileni.md` (podporované archivy) upraven.
- **Úprava `prispevek.py` (ř. 96 a 118), bez níž by převzetí rozbilo odesílání:** `kniha_z_url` teď vrací knihu i pro archivy bez indexu (archiv indexu `None`) – zápis z nich se vyřadí jako „nepodporuje“ (dřív by odešel s `archiv: null`); do indexu jde id knihy přes `sdileni.kniha_indexu` (u AHMP 8 znaků, ne celý xid z mapy).
- **Nepřevzato** (patří k odesílání, které u nás dělá `prispevek.py` jen do indexu): `obec`, `podpis_knihy`, `rozsah_knihy`, `knihy_obce`, `odeslat --znovu`, body do mapy.
- **Ověřeno:** `tests/podminky/test_sdileni.py` 9/9 (nové `test_kniha_z_url_dalsi_archivy` z upstreamu a `test_kniha_z_archivu_bez_indexu`), proti `HEAD` 3 selžou; `tests/podminky/test_prispevek.py` 7/7 (nový `test_ahmp_do_indexu_pod_8_znaky`), se starým `prispevek.py` a novým `sdileni.py` 3 selžou; `tests/podminky/*` všechny projdou. Živě neověřeno (mapa pro nové archivy).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 4: prohlížeč fotek na celou obrazovku (2026-12-13)

- **Převzato:** prohlížeč fotografií z upstreamového `Gallery.astro` (dialog na celou obrazovku; počítač: šipky ‹ › a ←/→, Esc zavře; mobil: svislý seznam od vybrané fotky; tlačítko Zpět prohlížeč zavře, obnovení stránky ho otevře na téže fotce; bez JS nebo s Ctrl/Cmd odkaz otevře obrázek jako dřív). Upstreamovou galerii se skupinami a dvojicemi tehdy–dnes nemáme (skupina 6), proto nová komponenta `components/Fotky.astro` = naše mřížka `.docs` + prohlížeč; nahradila tři stejné mřížky na stránce domu, osoby a příběhů. Skeny zápisů (`Record.astro`, `zdroj/[key].astro`) a mapy (`mapy.astro`) se dál otevírají v nové kartě – mají vlastní zobrazení s plným rozlišením a vyznačením.
- **Rozměry pro mobil:** export dává k fotce `w` a `h` výřezu (rámeček drží poměr stran, než se obrázek načte). Upstream má `rozmery_snimku` v `export_web.py`; u nás v `platnost.py`, protože fotky domů skládá `domy_web.py`.
- **Ověřeno:** `tests/web/test_export_domy.py` 27/27 (nový případ rozměrů v přehledu, u domu i u osoby), proti `HEAD` nový případ selže; ostatní `tests/web/*` projdou. Chování a vzhled na statické stránce ve vestavěném prohlížeči (CSS a skript z komponenty, obrázky jako SVG v `data:`): 800 px – otevření na vybrané fotce, ←/→, zakázaná šipka na konci, Esc zavře, odebere záznam historie a vrátí fokus; 375 px – svislý seznam, poměr stran z `--pomer`, šipky skryté. **Neověřeno:** sestavení Astrem (v sandboxu `npm` nejde), tlačítko Zpět a obnovení stránky naživo, skutečný telefon.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: `pribeh_stranka.py` (2026-12-13)

- **Proč:** příběh šel dosud ukázat jen na sestaveném webu; kdo web nemá nebo ho nechce zveřejnit, neměl jak ho poslat rodině.
- **Převzato:** `shared/tools/pribeh_stranka.py` z `eb7e19c` celý (jedna HTML stránka s vloženými obrázky, `--slozka` s obrázky zvlášť, poznámky pod čarou, varování u obrázků bez souhlasu archivu přes `podminky.posoud_obrazek`) a test `tests/podminky/test_pribeh_stranka.py` (cesty upraveny, testovací JPEG z Pillow místo upstreamového `test_nastroje`).
- **Rozsah (uživatel zvolil):** pro oba skilly, ne jen pro dům jako upstream – rozložení `data/pribeh*.md` a `vyrezy/` je společné. Zmínka v `skills/rodokmen/SKILL.md` (Fáze 3, tabulka nástrojů, mapa souborů), `skills/dum/SKILL.md` (Fáze 5) a `reference/pribehy.md`; `vystup/` v `.gitignore` šablony (nástroj navíc zakládá `vystup/.gitignore` sám, takže stačí i starším projektům).
- **Naše úpravy proti upstreamu:** nápověda bez nabídky soukromého Artifactu (podle rozboru 2026-12-10); věta, že poznámky pod čarou na webu příběhu ověřené nejsou (upstream na ně přidává závislost `@astrojs/markdown-satteri`, skupina 6) – Astro web se v sandboxu nesestaví, takže to nejde ověřit. **Překonáno 2026-12-15:** poznámky web umí a sestavení v sandboxu jde (oddíl „… skupina 6: poznámky pod čarou“).
- **Ověřeno:** `tests/podminky/test_pribeh_stranka.py` 12/12 (s ImageMagickem na tomto Macu; větev bez ImageMagicku testem nepokrytá), ostatní `tests/podminky/*.py` bez pádu, `tests/aktualizace/test_aktualizace.py shared` 23/23. Opačný směr: proti `HEAD` bez nástroje test selže už na importu.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: `kniha.py` (2026-12-13)

- **Proč:** `heimatbuch.py` knihu v DNB najde, ale kde si ji v Česku půjčit, musel uživatel zjišťovat ručně z odkazu na Knihovny.cz; a bez obsahu knihy nebylo vidět, jestli má kapitolu o obci, takže se objednávala celá.
- **Převzato:** `shared/tools/kniha.py` z `eb7e19c` (Knihovny.cz API: knihovny, které knihu mají; DNB přes `heimatbuch.sru`, u titulů s naskenovaným obsahem odkaz na PDF `d-nb.info/<idn>/04`) a test `tests/podminky/test_kniha.py` (cesta upravena, přidán test limitu 30 s). Uživatel zvolil `shared`, tedy pro oba skilly (Heimatbuch se soupisem domů a majitelů pomůže i rodokmenu); zmínka v `skills/dum/SKILL.md` (Fáze, místní dějiny), v tabulce nástrojů `skills/rodokmen/SKILL.md` a v `heimatbuch.kde_pujcit`.
- **Naše úprava proti upstreamu:** bez `slusne.instaluj()` – náš `slusne.py` tu funkci nemá a brzdu zapíná importem (jako u `heimatbuch.py`); upstreamový kód by u nás spadl na `AttributeError`.
- **Šetrnost a podmínky:** `www.knihovny.cz` robots.txt „Crawl-delay: 30“ a cestu `/api/` nezakazuje (ověřeno 13. 12. 2026) → `slusne.LIMITY["knihovny.cz"] = (30, 30)`. API portál sám nabízí na stránce *Nástroje a materiály* („API pro vyhledávání, načítání záznamů…“, https://www.knihovny.cz/Content/nastroje-a-materialy), bez registrace; samostatné podmínky užití API jsem nenašel (`/Content/podminky-uzivani` 404). `d-nb.info` robots.txt nezakazuje nic. Obojí zapsáno do `podminky.json` a `reference/podminky.md` (u DNB řádek doplněn o `kniha.py`). Pozor: `curl` na `d-nb.info` v sandboxu padá na certifikát (self-signed v řetězu), Python `urllib` projde.
- **Ověřeno:** `tests/podminky/test_kniha.py` 6/6, ostatní `tests/podminky/*.py` bez pádu, `tests/aktualizace/test_aktualizace.py shared` 23/23; jeden ostrý běh `kniha.py "Rund um den Turmberg"` rc=0 (Knihovny.cz 1 záznam ve `vkol`, DNB 3 tituly s PDF obsahu).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: `ocr.py` a `ocr_hledej.py` (2026-12-13)

- **Proč:** naskenovaný tisk bez textové vrstvy (kronika, Heimatbuch, schematismus) se dosud dal jen číst stránku po stránce jako obrázek; a jména v OCR textech (i z `kramerius.py text`) se hledala grepem, který mine zkomoleniny fraktury (Gansbauden → Sansbauben), ſ/ß/ü a slova rozdělená přes řádek.
- **Převzato (uživatel zvolil oba do `shared`, pro oba skilly):** `shared/tools/ocr.py` (OCR Tesseractem po stranách do `pracovni/ocr/<dokument>/`, manifest a dodělání, nastavení `data/ocr.json`, stažení modelu jen po souhlasu přes `slusne.py` s kontrolou sha256), `shared/tools/ocr_hledej.py` (hledání se záměnami podle `data/ocr_zameny.json`, výchozí rovnocennosti, kandidáti s návrhem pravidla), `shared/reference/ocr.md`, testy `tests/podminky/test_ocr.py` a `test_ocr_hledej.py`. Zmínky v obou `SKILL.md` (návody, Fáze 1 u naskenovaných materiálů, oddíl *Hledání v OCR textech* / mapa souborů a nástrojů).
- **Nová závislost je volitelná:** Tesseract (≥ 4) a pro PDF Poppler. Bez nich `ocr.py stav` vypíše návod pro systém; `brew`/`winget` spustí Claude jen po souhlasu, `sudo` nikdy. `ocr_hledej.py` je čistý Python.
- **Naše úpravy proti upstreamu:** `ocr.py` bez `slusne.instaluj()` a bez kontroly `slusne._instalovano` (náš `slusne.py` brzdu zapíná importem; s upstreamovou kontrolou by `ocr.py` hlásil „stahování vypnuto“ a model by nestáhl) – fail-closed zůstává: bez `slusne.py` stahování odmítne. `reference/ocr.md` bez odkazů na `dnnt.py` (zatím nepřevzatý; při převzetí vrátit). Test `test_ocr_hledej.py` kontroluje zmínky v obou našich `SKILL.md` a nese navíc třídu `TestOcrHledejProjekt` z upstreamového `tests/test_nastroje.py` (zápis pravidel `pridej`/`odeber` skutečným nástrojem v projektu z našeho `novy_projekt.py --bez-webu`, včetně souběžného zápisu pod zámkem `zapis.zamek`).
- **Zdroj modelů – vědomé rozhodnutí:** výchozí model `german_print` (a `frak2021`) leží na `ub-backup.bib.uni-mannheim.de`, jehož robots.txt má `User-agent: *` / `Disallow: /` (ověřeno 13. 12. 2026) a skupinu Claude-User nejmenuje. Podle našeho pravidla v `reference/podminky.md` (robots.txt zastaví nástroj, jen když jmenuje Claude-User; jinak jde o jeden konkrétní požadavek na pokyn uživatele) se jedno stažení modelu po souhlasu pouští; stejně to dělá upstream (jeho `slusne.py` dodržuje jen skupinu, která agenta jmenuje). Zapsáno do `podminky.json` a `podminky.md` i s ruční cestou. Licence těchto modelů je neuvedená; modely z GitHubu (`tessdata_best`, Apache-2.0) jdou přes `github.com`, který brzda nebrzdí.
- **Ověřeno:** `test_ocr.py` 51/51, `test_ocr_hledej.py` 63/63 (ResourceWarning ze souběžného testu upstreamu, ne chyba), ostatní `tests/podminky/*.py` bez pádu, `tests/aktualizace/test_aktualizace.py shared` 23/23. Ostrý běh v dočasném projektu: obrázek s textem → `ocr.py` se systémovým modelem `deu` (Tesseract 5.5.4, Homebrew) rc=0, text správně; `ocr_hledej.py hledej Gansbauden` 1 nález. Neověřeno: `ocr.py stahni` naživo (model nestažen), PDF přes Poppler naživo (jen v testech s falešným programem), Windows a Linux.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: `obeti.py` a `souhlas.py` (2026-12-13)

- **Proč:** u městského domu i u předků z 20. století chyběla cesta k deportovaným za nacismu; Databáze obětí (holocaust.cz) má u mnoha obětí adresu v protektorátu s číslem domu, transporty a osud, ručně se ale prochází po jedné oběti.
- **Převzato (uživatel zvolil `shared`, pro oba skilly):** `shared/tools/obeti.py` (`ulice` podle ulice a čísla domu, `hledat` podle jména, `detail`), `shared/tools/souhlas.py` (pojistka souhlasu s podmínkami databáze) a test `tests/podminky/test_obeti.py`. Upstream je má jen pro dům, sám je převzal z rodokmen-plus (MIT, © srameko), kde byly ve skillu rodokmen – hledání podle jména se hodí rodokmenu, podle adresy domu. Zmínka v `reference/portaly.md` (oddíl *Oběti 2. světové války*, ne nový oddíl jako upstream – je to tentýž koncept), `reference/prameny.md`, tabulce nástrojů `skills/rodokmen/SKILL.md`, `podminky.json`, `reference/podminky.md` a v README (soubor stavu mimo projekt).
- **Souhlas – vědomé rozhodnutí:** databáze při vstupu chce potvrzení podmínek (citlivé údaje, osobní odpovědnost). Nástroj bez zapsaného souhlasu nic nestáhne (kód 4); zapsat ho jde jen v terminálu s ručně napsaným „ano“. Claude ho nespouští ani nepotvrzuje – drží to pravidlo ve skillu, kód to vynutit neumí (Claude by mohl soubor stavu napsat sám). Souhlas platí 30 dní a jen pro dané znění (otisk); znění v nástroji se shoduje s webem (ověřeno 13. 12. 2026).
- **Naše úpravy proti upstreamu:** bez `slusne.instaluj()` (náš `slusne.py` brzdu zapíná importem a pokryje i vlastní opener nástroje přes `http.client`); stav souhlasu v `~/.cache/rodokmen_souhlas` (jako `rodokmen_slusne`), ne `~/.cache/dejiny-domu/souhlas`; `#!` doplněn; v testu přidán platný souhlas, neplatnost při změně znění a odmítnutí jiné odpovědi než „ano“.
- **Podmínky:** robots.txt holocaust.cz zakazuje jen admin a vyhledávání jinde (`/en/search-result/`…), `/databaze-obeti/` ne (13. 12. 2026). Licenci CC BY-NC, kterou upstream uvádí v `podminky.json`, jsem na stránce nápovědy ani úvodní stránce nenašel – zapsáno jako neověřené. Do výstupu jen fakta s citací a odkaz na oběť; dokumenty a fotky patří Národnímu archivu nebo dárcům.
- **Ověřeno:** `tests/podminky/test_obeti.py` 9/9, ostatní `tests/podminky/*.py` bez pádu, `tests/aktualizace/test_aktualizace.py shared` 23/23; naostro jen pojistka (`obeti.py detail 1-x` bez souhlasu rc=4). Ostré hledání v databázi neproběhlo – vyžaduje souhlas uživatele. `tests/kontrola` chtějí cestu jako argument a `tests/verze` lokální port (sandbox), změny se jich netýkají.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: `dnnt.py` (2026-12-14)

- **Proč:** většina tisku 20. století (adresáře, ročenky, noviny, Stavitelské listy) je v Krameriu NK neveřejná, ale v režimu DNNT. `kramerius.py` ji najde a označí, dál ale nepomohl: chyběly úryvky z neveřejných stran, cesta k veřejné kopii v jiné knihovně a způsob, jak uživatel neveřejné stránky přečte a předá fakta. `prameny.md` a `kramerius.py` už na `portaly.md` → DNNT a na `dnnt.py` odkazovaly, oddíl ani nástroj ale neexistovaly.
- **Převzato (uživatel zvolil `shared`, pro oba skilly, výchozí `--max 200` beze změny):** `shared/tools/dnnt.py` z `eb7e19c` (`hledej` s úryvky a veřejnými kopiemi v ČDK, `--ulozit` = seznam `.tsv` a čtecí list `.html` s poznámkami uživatele, `kontext`, `ocr` jen veřejných stran, `adresa`; `js`/`rozbal` vypnuté), oddíl *DNNT* do `shared/reference/portaly.md`, řádek v tabulce nástrojů `skills/rodokmen/SKILL.md`, odkazy v `reference/ocr.md` a v nápovědě `kramerius.py stranky`. Ze seznamu „Nástroje, které tu zatím nejsou“ v hlavičce `prameny.md` vyškrtnut `dnnt.py` a s ním i `commons.py`, `geolab.py`, `pamatky.py`, které už u nás jsou.
- **Zvážené a zavržené:** snížit výchozí `--max` na 50 (návrh Clauda kvůli hromadnému sbírání úryvků z neveřejných stran). Uživatel ho nechal na 200 jako upstream: podmínky se týkají přihlášené služby, úryvky vydává veřejné vyhledávání a nástroj čeká podle `slusne.py`.
- **Naše úpravy proti upstreamu:** bez `slusne.instaluj()` (brzda se u nás zapíná importem); kontrola složky projektu (`data/STAV.md`) přesunuta z úrovně modulu do `main()`, aby šel modul importovat v testu. V `portaly.md` vynechána upstreamová tvrzení o registraci v jednotlivých knihovnách (Městská knihovna v Praze přes Bank iD apod.), protože jsem je neověřil. Přidán příklad hledání předka jménem s obcí.
- **Podmínky:** Všeobecné podmínky NDK-DNNT ze 4. 7. 2025 (`https://ndk.cz/img/podminky-zpristupneni.pdf`, odkaz z dnnt.cz, přečteno 14. 12. 2026): služba jen pro osobní čtení registrovaných čtenářů zapojených knihoven z území ČR, vše kromě čtení (rozmnožování, stahování, ukládání, kopírování, šíření) zakázáno, za „robotizované“ vytěžování smí NK přístup odepřít. Vyhledávací API podmínky neupravují. `https://ndk.cz/knihinst.json`: 311 knihoven, sloupce knihovna, přihlášení, vzdálená registrace, terminál, kraj, obec (14. 12. 2026). Zapsáno do `portaly.md` a do řádku Kramerius NDK v `podminky.md`. `kramerius5.nkp.cz` a ČDK už v `podminky.json` byly.
- **Ověřeno:** nový `tests/podminky/test_dnnt.py` 10/10 (upstream k `dnnt.py` test nemá). Test pokrývá přístup podle štítků, překlad dotazu pro ČDK, odmítnutí divného pid a klíče, čtecí list (jen neveřejné stránky, escapování, smazání starého listu), `adresa` s rozděleným slovem a odmítnutí `js`/`rozbal`. Upravený `test_kramerius.py` 26/26: test `test_stranky_neodkazuje_na_dnnt_py` obrácen na `test_stranky_odkazuje_na_dnnt_py`. Ostatní `tests/podminky/*.py` bez pádu, `tests/aktualizace/test_aktualizace.py shared` 23/23. Ostrý dotaz na NK nástrojem neproběhl.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: nepovinný `truststore` v `slusne.py` (2026-12-14)

**Rozhodnuto 2026-12-14.**

- **Proč:** na firemní síti se SSL inspekcí a na Windows, kde si systém kořenové certifikáty stahuje až při potřebě, nástroje padaly na `CERTIFICATE_VERIFY_FAILED`, ačkoli web v prohlížeči šel. Balíček `truststore` nechá Python ověřovat certifikáty systémem jako prohlížeč, ověřování tedy zůstává zapnuté.
- **Převzato (uživatel zvolil převzít s upravenou radou):** v `shared/tools/slusne.py` (pro oba skilly) při zapnutí brzdy `import truststore` + `inject_into_ssl()`, když balíček chybí, nic se neděje. Obal `send` při `ssl.SSLCertVerificationError` bez načteného `truststore` vypíše radu a chybu nechá projít. Nová povinná závislost nevzniká.
- **Naše úpravy proti upstreamu:** upstreamová rada „`python -m pip install truststore` (bez --user)“ míří na Windows. Na macOS s Pythonem z Homebrew narazí na PEP 668 (`externally-managed-environment`) a u Pythonu z python.org bývá příčinou nespuštěný `Install Certificates.command`. Rada v nástroji je proto krátká a odkazuje na nový oddíl *Certifikát na firemní síti* v `shared/reference/instalace.md`, kde je postup pro Windows i macOS (`--break-system-packages` u Homebrew, instalaci potvrzuje uživatel). Napojení je na náš obal `send_` (upstream má jinou stavbu `instaluj()`). Test je samostatný skript ve stylu `tests/brzda/`, ne `unittest`.
- **Zvážené a zavržené:** převzít radu beze změny (na macOS by zavedla do chyby `externally-managed-environment`); jen rada bez importu (firemní sítě by dál nešly); nepřebírat.
- **Ověřeno:** `tests/brzda/test_certifikat.py` 3/3, proti `HEAD` 2/3 (chybí rada). Test potřebuje `openssl` a lokální port, proto v sandboxu Claude Code jen mimo něj. `test_rozpocet.py` 10/10, `test_mezipamet.py` 15/15. Se skutečně nainstalovaným `truststore` ani na firemní síti neověřeno (na tomto Macu balíček není).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 5: `ortofota.py` a pravidlo *podoba domu v čase* (2026-12-14)

**Rozhodnuto 2026-12-14.**

- **Proč:** `prameny.md` (tabulka i oddíl o leteckých snímcích) a `podminky.md` na `ortofota.py` odkazovaly, nástroj ale u nás nebyl. Pravidlo *podoba domu v čase* bylo ve skupině 3 odložené, aby přišlo až s nástrojem, který stáhne celou řadu ročníků (`decisions.md`, „… skupina 3: pravidla jen pro dům“).
- **Převzato (uživatel zvolil celý nástroj i s kraji):** `shared/tools/ortofota.py` z `eb7e19c` (ČÚZK 1998–2023 a ročníky Jihočeského, Plzeňského, Jihomoravského a Zlínského kraje, které ČÚZK u domu nemá; krajské snímky jen ke čtení, `--zapsat` je nezapisuje). Dále 5 serverů v `shared/tools/podminky.json` (`geoportal.cuzk.gov.cz` výřez „ano“, 4 kraje „souhlas“), řádek *Ortofota krajů* v `shared/reference/podminky.md`, pravidlo *Podoba domu v čase* do *Fáze 3* `skills/dum/SKILL.md` (u nás odrážka v *Rozdíly pro dům*, ne bod 6 číslovaného seznamu jako upstream) a nástroj do výčtu *Nástroje jen pro dům*. `ortofota.py` vyškrtnut ze seznamu „Nástroje, které tu zatím nejsou“ v hlavičce `prameny.md`.
- **Zvážené a zavržené:** jen ČÚZK bez krajů (méně serverů, ale u domu bývá jen ~10 ročníků a změna domu se datuje hůř); nepřebírat a odkazy smazat.
- **Naše úpravy proti upstreamu:** bez `slusne.instaluj()` (brzda se u nás zapíná importem), hlavička „Původ“, `#!` ponechán jako u ostatních našich nástrojů.
- **Podmínky:** doloženo, že ortofota ČR jsou od 1. 7. 2023 otevřená data (Zásady užívání dat a služeb Zeměměřického úřadu z 23. 3. 2026, bod 1.2, `https://geoportal.cuzk.gov.cz/Dokumenty/Podminky.pdf`, odkaz z GetCapabilities služby; přečteno 14. 12. 2026). GetCapabilities `wms_ortofoto_archiv`: vrstvy 1998–2023, `Fees` NONE. Licenci CC BY 4.0 a formát citace „ČÚZK, rok“ jsem v zásadách výslovně nenašel – převzato z upstreamu a z našeho dřívějšího řádku v `podminky.md`, neověřeno. Texty „proc“ u krajů převzaty z upstreamu, neověřeny; „souhlas“ je nejpřísnější hodnota, takže chyba v nich nic nepustí do výstupu.
- **Ověřeno:** nový `tests/podminky/test_ortofota.py` 13/13 bez sítě (ročníky, prázdný a chybný snímek, krajský rok jen tam, kde ho ČÚZK nemá, neúplný snímek, chyba služby, zápis jen ČÚZK s citací a výřezem, servery v `podminky.json`); se starým `podminky.json` 12/13. Ostatní `tests/podminky/*.py` s návratovým kódem 0, `tests/aktualizace/test_aktualizace.py shared` 23/23. Živě: `ortofota.py serie 49.1951,16.6068 60 600 --jen cuzk_2003,cuzk_2015` v dočasném projektu – 2003 barevný snímek, 2015 „prázdné“. Krajské služby a `--zapsat` živě neověřeny. Upstream k nástroji test nemá.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 6: galerie se skupinami a dvojicemi (2026-12-15)

- **Proč teď:** dřív zavrženo „až bude potřeba skupinová galerie s dvojicemi tehdy – dnes“. Pravidlo *podoba domu v čase* a `ortofota.py` (skupina 5) dávají dvojicím stará × dnešní fotka materiál.
- **Převzato (uživatel zvolil doplnit do `Fotky.astro`, ne samostatnou `Gallery.astro`):** z upstreamového `Gallery.astro` skupiny (`web.json` → `galerie.skupiny`: název, úvod, pořadí; bez skupiny na konec), dvojice `par` se štítky tehdy/dnes a `format: "sirka"`, řazení `poradi`, vzájemná dvojice jen jednou, v prohlížeči fotka z dvojice jako samostatný snímek se štítkem. Platí pro stránku domu, osoby i příběhů (oba skilly).
- **Naše úpravy proti upstreamu:** pole jdou do exportu jen vyplněná (`platnost.galerie_snimku`, sdílená pro `export_web.py` i `domy_web.py`), takže starší projekty mají `site.json` beze změny a jedna skupina bez id se vykreslí jako dřívější mřížka bez nadpisu; nadpisy skupin jsou `h3` pod nadpisem stránky; druhá fotka dvojice se hledá i mezi všemi fotkami webu (dnešní snímek nemusí mít `osoby` ani `domy`); ve skupině jdou dvojice před mřížkou a prohlížeč ve stejném pořadí; upozornění v `kontrola.py` (`platnost.chyby_galerie`: `par` mimo seznam nebo sám na sebe, skupina mimo `galerie.skupiny`, `poradi` jako text, jiný `format`) – upstream je nemá.
- **Zvážené a zavržené:** jen dvojice bez skupin (méně kódu, ale skupiny s úvodem upstream používá a v jedné komponentě stojí málo); samostatná `Gallery.astro` vedle `Fotky.astro` (dva prohlížeče, duplicita).
- **Ověřeno:** nový `tests/web/test_galerie.py` 9/9 (upozornění a seskupování z hlavičky komponenty v Node), `tests/web/test_export_domy.py` 28/28 (nový případ polí galerie, proti `HEAD` selže), `tests/kontrola/test_verejne.py` 6/6 (nový případ, proti `HEAD` selže); ostatní `tests/web`, `tests/kontrola` a `tests/podminky` projdou (`test_cloudflare.py` a `test_overit.py` v sandboxu nejdou kvůli lokálnímu portu). **Neověřeno:** sestavení Astrem a vzhled dvojic v prohlížeči.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 6: poznámky pod čarou (2026-12-15)

- **Proč:** poznámky `[^1]` náš web vykresloval už dřív, ale s viditelným anglickým nadpisem „Footnotes“ a bez stylu, a `pribehy.md` je na webu zakazoval. Dřívější tvrzení, že na ně upstream „přidává závislost“, platí jen formálně: `@astrojs/markdown-satteri` 0.4.10 je v našem lockfile přes Astro; zapsal se do `package.json`, protože ho `astro.config.mjs` importuje přímo.
- **Převzato (uživatel zvolil i automatický převod):** české popisky v `astro.config.mjs`, `prameny_do_poznamek` v `export_web.py` (odkaz na `/zdroj/…` nebo cizí web za větou → poznámka; hlavní příběh, další příběhy, zajímavosti), sbalený seznam „Prameny (N)“ v `Base.astro` a styly. **Důsledek:** po aktualizaci se změní vzhled i hotových textů; soubory v `data/` se nemění.
- **Naše úprava proti upstreamu:** převádí se jen odkaz, za kterým věta nepokračuje (malé písmeno, číslice, interpunkce, i na dalším řádku). Upstream bral tečku zkratky jako konec věty, takže z „např. [zápis](…) z roku 1750“ zmizelo slovo „zápis“. Dvojtečka není konec věty; konec věty smí být tučný (`**…**`).
- **Nepřevzato:** `group_buttons` (tlačítka skupin v zajímavostech) a styly zrušující kartičky odkazů – náš web je nemá.
- **Zvážené a zavržené:** jen ručně psané poznámky (doporučení Clauda, hotové texty beze změny).
- **Ověřeno:** nový `tests/web/test_poznamky.py` 15/15, proti `HEAD` 0/15. Ukázkový projekt (`novy_projekt.py --ukazka --dum`) sestavený Astrem v sandboxu (591 stránek, `npm ci` s `registry.npmjs.org`), v prohlížeči rozbalení, zvýraznění a čárka mezi čísly. Dřívější poznámka, že se web v sandboxu nesestaví, tedy neplatí; mimo sandbox je potřeba jen lokální server. **Neověřeno:** mobil, tisk (sbalený seznam se nevytiskne).

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 6: `menu.navic` s polem `za` (2026-12-15)

**Rozhodnuto 2026-12-15.**

- **Proč:** odkaz na vlastní stránku webu (např. „Sousedé“) šel do menu přidat jen úpravou `Base.astro`, tedy souboru šablony, která se pak při aktualizaci projektu slaďuje s novou verzí.
- **Převzato:** `menu.navic` ve `web.json` (`url`, `nazev`) a `platnost.chyba_adresy_menu` (adresa jen na stránku tohoto webu). Popsáno ve `web.md`.
- **Naše úprava proti upstreamu (uživatel zvolil):** místo čísla skupiny `skupina` 1–3 pole `za` = adresa položky, za kterou se odkaz zařadí; bez něj, nebo když ta položka v menu není, konec první skupiny. Upstream má vždy tři skupiny, u nás jich je podle projektu dvě až čtyři, takže číslo by po přidání domu k rodokmenu ukazovalo jinam. Logika je v `src/lib/menu.js` (`sNavic`), kontrola tvaru v `platnost.chyby_menu`, společná pro `kontrola.py` i export. Export na rozdíl od upstreamu skončí chybou i u chybějícího názvu a špatného tvaru `menu`, ne jen u špatné adresy – jinak by položka na webu tiše chyběla.
- **Vědomě bez kontroly:** že `za` v menu opravdu je a že stránka na `url` existuje. Seznam adres menu je jen v `Base.astro` a druhá kopie v Pythonu by se rozešla (stejně jako u `menu.popisky`).
- **Zvážené a zavržené:** zápis shodný s upstreamem (číslo skupiny); nepřebírat.
- **Ověřeno:** `tests/web/test_menu_popisky.py` 21/21 (proti `HEAD` 9/21), `test_export_domy.py` 30/30 (proti `HEAD` 29/30), `tests/kontrola/test_verejne.py` 8/8 (proti `HEAD` 7/8), `tests/podminky/test_platnost_odkazy.py` projde; ostatní `tests/web`, `tests/kontrola`, `tests/podminky` a `tests/aktualizace` projdou (`test_cloudflare.py` a `test_overit.py` mimo sandbox). Ukázkový web s vlastní stránkou sestavený Astrem (591 stránek): odkazy jsou v menu a stránka se v něm označí jako aktuální. **Neověřeno:** vzhled v prohlížeči a na mobilu.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 6: `pojmy` (2026-12-15)

**Rozhodnuto 2026-12-15.**

- **Proč:** web domu všude psal „obec“, „ves“ a „od návsi“, i když dům stojí v osadě nebo městské čtvrti. `menu.popisky` změní jen položku menu; nadpisy, tlačítka a vzdálenost šly změnit jen úpravou souborů šablony.
- **Převzato (uživatel zvolil celé):** `web.json` → `pojmy` (`misto`, `misto_2`, `stred`) v menu, na úvodu, na stránkách obce, domů, starých map a příběhu obce, na přepínači mapy a ve vzdálenosti „… od“; upozornění v `kontrola.py`. Popsáno ve `web.md`, zmínka ve fázi 6 `skills/dum/SKILL.md`.
- **Naše úprava proti upstreamu:** je-li vyplněný jen jeden z tvarů `misto` a `misto_2`, web nepoužije ani jeden a zůstane „obec“; upstream by míchal „obec“ a „osady“. Logika je v samostatném `src/lib/pojmy.js` bez importů, aby šla testovat v Node bez Astra.
- **Nepřevzato:** věty s `pojmy` na stránkách, které v naší šabloně takový text nemají (`mapa`, `zapisy`, `zajimavosti`, `zdroj`, rozcestník příběhů). Adresa `/obec/` a druh místa „Sousední vsi“ zůstávají jako v upstreamu.
- **Zvážené a zavržené:** převzít jen `stred` (nadpisy by dál psaly „obec“); nepřebírat.
- **Ověřeno:** nový `tests/web/test_pojmy.py` 23/23, proti `HEAD` 3/23; ostatní sady, které jdou pustit v sandboxu, projdou. Ukázkový projekt s domy sestavený Astrem: bez `pojmy` je všech 594 stránek HTML shodných s `HEAD` (až na názvy souborů v `_astro`), s osadou sedí texty na pěti stránkách. V prohlížeči na počítači i v šířce 375 px přepínač „Osada“ a bublina „600 m od kapličky“. **Neověřeno:** aktualizace projektu, který má `STRED` v `places.js` ručně upravený.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 6: stránka „Co je nového“ (2026-12-16)

**Rozhodnuto 2026-12-16.**

- **Proč:** kdo se na web rodiny vrací, nepozná, co od minula přibylo. Není to výpis novinek skillu po aktualizaci, jak ji popisoval rozbor, ale novinky webu pro jeho čtenáře.
- **Převzato (uživatel zvolil, Claude doporučoval odložit za vydání):** `data/novinky.md` → stránka `/novinky/`, položka menu za „Zajímavosti“ a na úvodu nejvýš 3 oddíly z posledních 92 dní; `"novinky": false` ve `web.json` stránku vypne. Popsáno ve `web.md` a `data.md`, zmínka ve fázi 5 `skills/rodokmen/SKILL.md`. Platí pro rodokmen i dům.
- **Naše úprava proti upstreamu:** dělení na oddíly je v `platnost.rozdel_novinky`. `kontrola.py` prochází novinky i na citlivé věci; datum v nadpisu přitom vynechá, jinak by „nedávná“ byla každá novinka. `zapis.py --smazat` nesmaže zápis, na který novinky odkazují.
- **Ověřeno:** `tests/web/test_novinky_hosting.py` 27/27 (společný s hostingem, proti `HEAD` 7/27). Ukázkový web sestavený Astrem s novinkami i bez nich (bez nich stránka ani odkaz nevzniknou), vzhled v prohlížeči na počítači i v šířce 375 px.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c, skupina 6: `prihlaseni.hosting` (2026-12-16)

**Rozhodnuto 2026-12-16.**

- **Proč:** na běžném webhostingu (FTP) přihlašovací otázka nefunguje, web tam chrání jen heslo nastavené v administraci hostingu. Export takový web bral jako otevřený, skryl fotky s `verejne: false` a nasazení odmítl.
- **Převzato (uživatel zvolil, Claude doporučoval vynechat):** `"prihlaseni": {"hosting": true}` a návod *Vlastní webhosting (FTP)* ve `web.md`. Nahrazuje dřívější „`prihlaseni.hosting` nepřevzato“ u skupin 1 a 4.
- **Naše úprava proti upstreamu:** upstream pustí s `hosting` jakékoli `--nasazeni`, tedy i `npm run nasadit` na Netlify, kde heslo hostingu neplatí a web by byl otevřený. U nás samotné `--nasazeni` `hosting` nestačí a pro FTP je `--nasazeni --hosting`, které naopak neuzná samotnou odpověď na otázku. Platí jen přesné `true`; `otevreny` spolu s `hosting` nebo jiná hodnota je chyba v kontrole i v exportu.
- **Vědomě bez kontroly:** že heslo na hostingu opravdu je. Skill to nezjistí, `web.md` proto chce ověření v anonymním okně i na adrese obrázku.
- **Nepřevzato:** brána `.htaccess` pro Apache, dál jen na přání.
- **Ověřeno:** testy výš. **Neověřeno:** nasazení na skutečný webhosting.

## Aktualizace z 0.10.3 před vydáním: ověření a `vystup/` v `.gitignore` (2026-12-16)

**Rozhodnuto 2026-12-16.**

- **Proč:** větev hodně mění šablonu webu a chyba při aktualizaci by poškodila weby, které už lidé mají.
- **Postup:** dva projekty ze značky `v0.10.3` (`--ukazka --dum`, doplněný jeden dům a jedna stará mapa), aktualizované stavem `9644130`. Jeden bez úprav, druhý s vlastním `STRED`, položkou menu v `Base.astro`, stylem, stránkou a zásahy do `FamilyMap.astro` a `kontrola.py`.
- **Výsledek:** `npm install`, `npm run data`, `npm run build` i `kontrola.py` prošly u obou, kontrola bez nových upozornění. Web má stejné stránky jako před aktualizací a text se liší jen na `/mapy/` (odkaz „Plné rozlišení“). V `data/` se nic nepřepsalo, jen přibyly `indexy/` a `ke_stazeni.md`.
- **Vlastní úpravy zůstaly všechny:** `STRED` a menu skončily *Ke kontrole* (web s nimi dál funguje), ostatní se sloučily nebo ponechaly. Po převzetí nové šablony, přesunu do `pojmy.stred` a `menu.navic` a `--vyreseno` se web sestaví a další aktualizace soubory nehlásí.
- **Nalezená chyba a oprava:** `pribeh_stranka.py` tvrdí, že `vystup/` (soukromé kopie příběhů s obrázky) nejde do gitu, ale aktualizace uměla do staršího `.gitignore` doplnit jen `knihy/`. `novy_projekt.py` teď doplní obojí (`gitignore_slozky`), existující zápis nezdvojí. `tests/aktualizace/test_aktualizace.py` 24/24, proti `HEAD` 23/24.
- **Neověřeno:** vzhled v prohlížeči, projekt jen s domy (`--jen-dum`), projekty starší než 0.10.3 a Windows.

## Kontrola v prohlížeči před vydáním: dvě opravy poznámek pod čarou (2026-12-16)

**Rozhodnuto 2026-12-16.**

- **Postup:** zkušební projekt aktualizovaný z 0.10.3, doplněný o galerii (dvě skupiny, dvojice na výšku i s `format: "sirka"`, fotka bez skupiny), poznámky pod čarou v příběhu i v zajímavostech a `menu.navic`. Web sestavený Astrem, prohlédnutý v šířce 1280 a 375 px.
- **V pořádku:** galerie i prohlížeč na celou obrazovku, položka `menu.navic` v menu na počítači i na mobilu, čárka mezi dvěma čísly poznámek za sebou.
- **Chyba 1:** klik na číslo poznámky odskočil na pramen, ale ten skončil schovaný pod přilepenou horní lištou. `scroll-margin-top` měl jen návrat do textu; teď ho mají i položky seznamu pramenů.
- **Chyba 2:** dlouhá adresa v poznámce roztáhla stránku na mobilu z 375 na 750 px. Opraveno zalamováním (`overflow-wrap`) na celém `.prose`, ne jen v poznámkách, protože totéž udělá adresa přímo v textu.
- **Ověřeno:** po opravě je pramen pod lištou vidět v obou šířkách a stránka má na mobilu 375 px. `tests/web/test_poznamky.py` 17/17 (dvě nové kontroly hlídají jen přítomnost pravidel v CSS). Všech 80 testovacích sad prošlo.
- **Neověřeno:** tisk poznámek, jiný prohlížeč než vestavěný Chromium.

## Číslo vydání po přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c: 0.10.4

**Rozhodnuto 2026-12-16 (uživatel).** Vydání obsahuje skupiny 1–6, tedy hlavně nové funkce.

- **Zvoleno 0.10.4:** navazuje na naši řadu (0.10.3). Tag není u upstreamu `sarsonj` (k 16. 12. 2026 má poslední `v0.12.3`) ani u nás.
- **Zavrženo 0.13.0 (doporučoval Claude):** podle `docs/vydani.md` zvedají nové funkce prostřední číslo a 0.13.0 je první volné nad upstreamem. Stejná volba jako u 0.10.3.
- **Vědomý důsledek:** číslo vypadá jako oprava, ačkoli přibyly nové funkce; CHANGELOG to říká obsahem. Pravidlo v `docs/vydani.md` se nemění, 0.10.4 je výjimka.
- **Postup:** podle rozhodnutí z 2026-12-09 se nejdřív sloučí `fix/upstream-dum-opravy` vlastním PR, číslo verze a CHANGELOG jdou až na `chore/release-0.10.4` z `main`.
- **Hlavičky „Původ“** doplněné o `eb7e19c` tam, kde se opravdu převzalo a chyběly: `podminky.md`, `podminky.json`, `prameny.md`, `domy_web.py`, `soal_zoomify.py`, `skills/dum/SKILL.md`, stránky `domy`, `obec`, `pribehy/[slug]` a `domy.css`. U `pamatky.py` a `heimatbuch.py` ne, kód z `eb7e19c` nemají.
- **Provedení (2026-12-16):** PR #19 (práce, merge `d2414fd`) a PR #20 (`chore/release-0.10.4`, merge `d9fdf8f`), tag a vydání `v0.10.4` na `d9fdf8f`. Hlavní checkout stažený na 0.10.4. Co zůstalo neověřené, je v `todo.md`, „Po vydání 0.10.4“.

## Přebírání `vzoha/dejiny-domu-skill` 5c1715b → eb7e19c: co se nepřebírá

**Zapsáno 2026-12-16 při úklidu `todo.md`**, seznam je z rozboru upstreamu z 2026-12-10 (skupina 7). Při dalším přebírání z téhož upstreamu se k těmto věcem nevracet bez nového důvodu.

- **Aktualizace webu v `novy_projekt.py`** (slučování vlastních úprav): náš mechanismus `.skill_sablona/` a `cekajici.json` je širší.
- **`heimatbuch.py`, změny z upstreamu:** závisí na `kniha.py`. Ten je od 2026-12-13 převzatý, takže tenhle důvod odpadl a změny jde při příštím přebírání posoudit znovu.
- **Pomocníci na Opus:** platí naše zúžení na čtení kurentu.
- **Odesílání ze `sdileni.py`:** u nás ho dělá `prispevek.py`, a to jen do indexu.
- **Bez zapsaného důvodu** (rozbor je jen vyjmenoval): User-Agent podle agenta, `commit_msg.py`, kořenové soubory upstreamu, rozcestník skupin zajímavostí a upstreamová `mapa.astro`.

## Přebírání `sarsonj/rodokmen-skill` 0.12.1 → 0.12.3 (2026-12-17)

Uživatel rozhodl převzít oba commity (`a92283a` 0.12.2, `9d3ef0d` 0.12.3), srovnáno přes `git diff 57b6964 9d3ef0d`. Převzaté je všechno kromě čísla verze, `README.md` a `CHANGELOG.md` upstreamu.

- **Nečitelný zápis (0.12.2):** oddíl „Když se zápis nedaří přečíst“ je v `matriky.md`, v `rodokmen/SKILL.md` a `dum/SKILL.md` je jen odkaz. Bod o kontrastu odkazuje na naše „Vybledlé písmo“ (máme navíc `--vylepsit`), aby pravidlo nestálo dvakrát. Údaj „z poloviny na dvě třetiny“ (Kolinec 1779) je měření upstreamu, sami jsme ho neověřili, a návod to říká.
- **Úřední knihy Porta fontium (0.12.3):** `adresa()` v `portafontium.py` je proti upstreamu rozšířená o stránky domů ze sčítání (`/iipimage/<id>`), které upstream nemá. Podle počtu lomítek by `portafontium.eu/iipimage/<id>` spadlo mezi úřední knihy, proto se první část adresy kontroluje. `svazek` zapisuje přes náš `zapis.py`. Brzda 10 s se nemění, platí pro celý portál.
- **`sdileni.py` a `prispevek.py` se nemění:** adresu svazku `/amtsbuch/…` nepoznají jako matriku, takže gruntovní kniha ze `svazky.json` do mapy ani indexu matrik nejde. To je záměr. Neplatí to pro odkaz na snímek zadaný přímo do `sdileni.py kniha` (chyba, viz `todo.md`, sekce o 0.12.2 a 0.12.3).
- **Skill `dum`:** gruntovní knihy jsou hlavně jeho pramen, proto odkaz na nástroj v `prameny.md` („Gruntovní knihy – jak na ně“, bod 2).

## Poznámky z uživatelova projektu 2026-11-28 až 12-16: index, `zarad.py`, `STAV.md` (2026-12-17)

Zdroj: `poznamky_pro_skill.md` uživatelova projektu. Poznámky do 2026-11-28 (po „genitiv otec/matka“) byly zapracované v dřívějších kolech, tohle je zbytek. Po zapracování se soubor v projektu vyčistil; původní znění je v gitu toho projektu (`79e777a`).

- **`indexy.py mapa`: víc rozsahů a oddíly.** Stejná potřeba se vrátila čtyřikrát (pokračování písmene za Z, oddíly N/O/Z). Oddíl je součást klíče (`H/N`), ne nová úroveň v JSON, takže staré evidence platí beze změny. Písmeno se počítá za přepsané, až jsou hotové všechny jeho zmapované oddíly.
- **Stejné řádky v jedné dávce se zapíšou všechny**, opakovaný import dál nic nepřidá (porovnává se počet výskytů). **Zavržené:** pořadí řádku na snímku jako nový sloupec (formát sdílíme s komunitním indexem) a přepínač `--i-shodne` (pomocník neví, kdy ho použít). **Cena:** překryv dvou pomocníků v jedné dávce se zapíše dvakrát, nástroj na to upozorní.
- **Nejisté datum se zkrátí, neodmítne** – mění rozhodnutí z 0.9.7 („1832[?]“ odmítnout). Důvod: kvůli jednomu řádku padala celá dávka. Čtené znění zůstává v `ostatni`, jistota „vysoká“ klesne na „střední“. Jednociferný den se nedoplňuje nulou, je to neúplné čtení.
- **Párování sloupců podle pořadí – mění dřívější návod „podle pořadí nikdy“.** Tři nezávislé zkušenosti (Krnsko 14 a další rejstříky) ukázaly opak: chybuje „nejbližší řádek“, pořadí je spolehlivé, když sedí počty a kotva. Bez shody počtů platí `[?]` dál.
- **`zarad.py`:** název nové matriky se skládá z polí stránky; ověřeno na 137 `obsah.txt` z eBadatelny v uživatelově projektu, na překlep upozornil dvakrát a pokaždé právem („Krnska 18“, „hryby-jesenik-04“). Existující záznam ve `svazky.json` se nepřejmenovává. Řádek v `ke_stazeni.md` podle názvu jen při jediné shodě. Smazání duplikátu dál pouští uživatel.
- **`prehled_svazku.py`** převzat od uživatele a zobecněn na všechny archivy; pevná tabulka farností nahrazena nepovinným polem `farnost` ve `svazky.json`. Projekt, který má vlastní skript stejného jména, ho při aktualizaci nahlásí ke sloučení.
- **`STAV.md`, `stopy.md`, výjimka v `CLAUDE.md`:** podle toho, co si projekt zavedl sám. Práh 25 kB je odhad. Aktualizace existující `STAV.md` ani `CLAUDE.md` projektu nepřepisuje, změna šablony platí jen pro nové projekty.
- **Nepřevzato:** zkrácení `SKILL.md` na rozcestník (poznámka ho nabízela místo výjimky v `CLAUDE.md`; úspora výjimky není změřená); volba „sloupec jmen + sloupec listu vedle sebe“ v `mapa_knihy.py` (stačí návod); spouštění `npm run data` přímo z `novy_projekt.py` (nespouští npm nikde; krok je v návodu).
- **Už vyřešené dřív:** `ramecek.py --stranka` (od 0.10.3; projekt měl tehdy 0.9.9).

## Číslo vydání po poznámkách z projektu a upstreamu 0.12.3: 0.10.5 (2026-12-17)

Uživatel dal pokyn vydat a číslo neurčil. Claude zvolil 0.10.5 podle jeho dvou předchozích voleb (0.10.3 a 0.10.4: držet naši řadu).

- **Kolize:** tag `v0.10.5` není u upstreamu ani u nás (`git ls-remote --tags`, 2026-12-17; upstream končí na `v0.12.3`).
- **Zavrženo 0.13.0:** první volné číslo nad upstreamem, podle pravidla by nové funkce zvedly `Y`; uživatel ho už dvakrát odmítl.
- **Postup:** nejdřív PR #23 (práce, merge `11d0dd7`), pak číslo verze na `chore/release-0.10.5` z `main`.
- **Ověřeno před vydáním:** projekt založený 0.10.4 (`--ukazka`) aktualizovaný na tento stav, `npm install`, `npm run data` a `npm run build` rc=0.
