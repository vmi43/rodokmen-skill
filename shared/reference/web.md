# Rodinný web – stavba, nastavení, zveřejnění

Web je statický (Astro + vyhledávání Pagefind), data bere z `data/` přes `tools/export_web.py`.
Stránky: úvod (lákadlo, statistiky, zajímavosti, mapa, rody, vějíř), příběh, zajímavosti, rody, stránka rodu,
mapa (OpenStreetMap), vějíř přes celou obrazovku s hledáním, seznam předků, zápisy (s výřezem, rámečkem, přepisem
a překladem), stránka osoby, rodiny, „Co hledáme“, výzkumný deník, hledání, „Co je nového“ (jen s `data/novinky.md`).

## Dům, obec a staré mapy (skill `rodokmen:dum`)

Je-li v projektu `data/domy.py`, přibydou k stránkám výš tyto (bez něj se nevytvoří, jen prázdné nelinkované `/domy/` a `/obec/`):

| stránka | co ukazuje | z čeho |
|---|---|---|
| `/obec/` | dějiny obce, mapa všech míst, odkaz na příběh obce | `OBEC`, `OBEC_UDALOSTI`, `mista.json` |
| `/domy/` | seznam domů | `D` v `domy.py` |
| `/dum/<číslo>/` | události, držitelé, obyvatelé, doklady; mapa, má-li dům `lat`/`lon`; vazba na osobu přes pole `os` | `domy.py`, `zaznamy.json` |
| `/mapy/` | staré mapy a letecké snímky, porovnání vedle sebe, prolnutí jen u map s ověřeně stejným výřezem (`ramecek.py --vyrez`); pod každou mapou odkaz „Plné rozlišení“ a s vyplněným `url` „Originál u zdroje“ (i v porovnání) | `data/mapy.json` |
| `/pribehy/<slug>/` | další příběhy; slug `cp<adresa>` přidá tlačítko na stránku domu, `obec` na stránku obce | `data/pribeh_<slug>.md` |

Obrázky z portálů, které bez souhlasu nedovolují zveřejnění (`podminky.posoud_obrazek`), export na veřejný web nedá; kontrola
v `kontrola.py` na to upozorní. Mapa domů bere místa z celého `mista.json`, takže v projektu s rodokmenem se objeví i místa předků
jako „Další místa“. Vzhled mapy a prolínání map zatím není ověřený v prohlížeči (Leaflet běží až v něm).

## Příkazy (ve složce `web/`)
| příkaz | co dělá |
|---|---|
| `npm install` | jednou na začátku (stáhne knihovny, ~1 minuta). **V sandboxu Claude Code** musí být povolený host `registry.npmjs.org` a sandbox smí psát jen do `~/.npm/_logs`, takže jinak padne na `EACCES` v `~/.npm`: pusť `npm install --cache "$TMPDIR/npm-cache"` |
| `npm run data` | převede data do webu (vždy po změně dat; funkční Python 3 vyhledá `scripts/data.mjs`) |
| `npm run build` | sestaví web do `dist/` |
| `npm run uklid` | smaže `dist/` a obrázky v `public/` (`npm run nahled` je obnoví) a uvolní tím místo; pouštěj po skončení práce s webem nebo po nasazení, ne po každém sestavení (to je vytvoří znovu, u velkého projektu minuty). Obrázky nechá, když k některému chybí originál ve `vyrezy/` nebo `zdroje/` |
| `npm run nahled` | data + build + náhled na http://localhost:4321 (Ctrl+C ukončí) |
| `npm run dev` | vývojový režim při úpravách vzhledu |
| `npm run nasadit` | data + build + nahrání na Netlify |
| `npm run overit` | kontrola nasazeného webu bez přihlášení (rodinná otázka × ochrana týmu Netlify) |

Náhled spouštěj na pozadí a uživateli pošli odkaz. Vzhled si ověř sám (snímek obrazovky přes prohlížeč, je-li k dispozici).

## `data/web.json`
```json
{
 "nazev": "Rodokmen Novákových",
 "popis": "Popis pro vyhledávače a sdílení (web je ale noindex).",
 "zapati": "Dohledáno v digitalizovaných matrikách SOA Zámrsk (portál ARON)",
 "kontakt": {"jmeno": "Petrovi", "email": "petr@example.cz"},
 "prihlaseni": {"uvod": "Tenhle web je jen pro rodinu.", "otazka": "Jak se jmenoval pes u babičky v Holicích?", "odpoved": "Alík"},
 "uvod": {"nadpis": "Lákavý nadpis", "odstavce": ["2–3 věty, které chytí"], "foto": "klic_obrazku_ve_vyrezech", "foto_popis": "…"},
 "pribeh": {"menu": "Příběh Nováků", "rod": 8, "tlacitko": "Přečíst příběh Nováků"},
 "zajimavosti_na_uvodu": [{"nadpis": "Nejstarší předek", "text": "Kovář Jan, asi 1825."}]
}
```
- `kontakt.jmeno` je ve 3. pádě („Napište Petrovi na …“).
- **Přihlášení:** otázka, na kterou zná odpověď jen rodina (ne snadno dohledatelná na sociálních sítích).
  Odpověď se porovnává bez diakritiky a velkých písmen. Na serveru i v cookie prohlížeče je jen její otisk (SHA-256),
  samotná odpověď se nikam neukládá. Krátkou nebo běžnou odpověď (jméno, obec) ale jde z otisku uhádnout zkoušením,
  proto ať ji uživatel nepoužívá jako heslo jinde. Bez odpovědi nasazení (`npm run nasadit`, `deploy-caprover`)
  skončí chybou; otevřený web jen výslovně přes `"otevreny": true` v `prihlaseni`.
  Na běžném webhostingu otázka nefunguje, tam chrání web heslo hostingu a `"hosting": true` (*Vlastní webhosting* níž).
  Je to lehká ochrana proti náhodným návštěvníkům, ne bankovní zabezpečení – citlivé věci na web nepatří.
- `uvod.foto` = klíč obrázku ve `vyrezy/` (ulož přes `vyrez.py`).
- `hlavni_dum` (jen projekt s domy): klíč domu v `domy.py`, o kterém projekt hlavně je (obvykle čp., `"12"`);
  úvodní stránka ho ukáže jako kartu a mapa ho zvýrazní. Bez něj první dům v pořadí. U projektu celé vsi nebo osady,
  kde jsou domy rovnocenné, `"hlavni_dum": false` – žádný dům se nezvýrazní.
- `pribeh`: `menu` a `tlacitko` pojmenuj podle hlavního rodu („Příběh Novákových“), `rod` = číslo rodu (8–15).
  Bez vyplněného `uvod` ukáže úvodní stránka aspoň název a `lead` příběhu. Viz `pribehy.md`.
- `galerie.skupiny`: názvy, úvodní věta a pořadí skupin fotek (`skupina` v `dokumenty.json`, viz `data.md`), např.
  `"galerie": {"skupiny": [{"id": "tehdy", "nazev": "Tehdy a dnes", "uvod": "Stará fotka a dnešní ze stejného místa."}]}`.
  Platí na stránce domu, osoby i příběhů; každá skupina dostane nadpis, fotky bez skupiny jdou na konec. Bez skupin
  a dvojic zůstane jedna mřížka jako dřív. Prohlížeč na celou obrazovku jde po fotkách v pořadí galerie, dvojici ukáže
  jako dva snímky se štítkem tehdy/dnes.
- `pojmy` (jen projekt s domy): jak se říká místu webu, když to není obec, např.
  `"pojmy": {"misto": "osada", "misto_2": "osady", "stred": "kapličky"}`. `misto` = 1. pád, `misto_2` = 2. pád, malým
  písmenem; vyplň oba, jeden sám web nepoužije a `kontrola.py` na to upozorní. Převezme je menu, nadpisy, tlačítka,
  přepínač na mapě a věty o místě; adresa `/obec/` a druh místa „Sousední vsi“ zůstanou. `stred` = 2. pád za „… od“
  ve vzdálenosti na mapě (náměstí, kapličky), jde vyplnit i samostatně; bez něj „středu <misto_2>“. Bez `pojmy` píše
  web obec / obce / návsi.
- `menu.popisky`: jiný popisek stávající položky menu podle adresy stránky, např.
  `"menu": {"popisky": {"/zapisy/": "Prameny", "/obec/": "Osada"}}`. Adresa přesně jako v menu (s lomítky na obou
  koncích); má přednost i před `pribeh.menu` a `pojmy`. Novou položku menu tím nepřidáš (na to je `menu.navic`), prázdný popisek se nepoužije.
- `menu.navic`: odkaz na vlastní stránku (`web/src/pages/<název>.astro`) v menu bez úpravy `Base.astro`, např.
  `"menu": {"navic": [{"url": "/sousede/", "nazev": "Sousedé", "za": "/obec/"}]}`. `za` je adresa položky menu, za kterou
  se odkaz zařadí (přesně jako v menu); bez `za`, nebo když ta položka v menu není, jde na konec první skupiny. Víc
  odkazů za stejnou položkou zůstane v pořadí zápisu. Adresa jen `/…` (stránka tohoto webu); jinou a položku bez názvu
  hlásí `kontrola.py` a export skončí chybou. Stránku samotnou `menu.navic` nevytvoří – bez ní odkaz vede na 404.
- `novinky`: `false` = uživatel stránku „Co je nového“ nechce; export ji nevytvoří ani s `data/novinky.md` a už se na ni
  neptej (*Novinky* níž). Jinak pole nevyplňuj.
- Šablona `web.json` je prázdná – název nastav hned, jak znáš příjmení výchozí osoby (`kontrola.py` hlásí zbytky ukázky).
- `nastroje_historie`: seznam jmen nástrojů (`["trebon.py"]`), která v `todo.md` a `STAV.md` zůstávají jako historie; `kontrola.py` je nehlásí jako chybějící.
- `citlive_schvaleno`: seznam úryvků textu, které uživatel na webu schválil (např. `["oběsil se ve stodole"]`) –
  `kontrola.py` je pak nehlásí jako `CITLIVÉ`. Úryvek musí obsahovat hlášené slovo; když se text změní, hlásí se znovu.

## Zveřejnění na Netlify (výchozí, zdarma)
1. Uživatel si založí účet na netlify.com (stačí přihlášení přes Google/GitHub) – udělá sám.
2. Přihlášení CLI (otevře prohlížeč) – dej uživateli: `! cd web && npx -y netlify-cli@latest login`.
   Když `!` nejde (cloudové prostředí): `npx -y netlify-cli@latest login --request "Rodokmen"` vypíše odkaz a číslo
   lístku – uživatel odkaz otevře a schválí, pak `npx -y netlify-cli@latest login --check <lístek>`.
3. Založení webu a propojení složky (interaktivní, jednou) – dej uživateli:
   `! cd web && npx -y netlify-cli@latest sites:create` (zvolí tým a název → adresa `https://<název>.netlify.app`),
   případně `npx netlify-cli link`, pokud web už existuje. Je-li uživatel už přihlášený, jde web založit i bez dotazů
   (můžeš spustit sám): `cd web && npx -y netlify-cli@latest sites:create --name <název> --account-slug <tým>`.
   **Windows:** když `!` běží ve Windows PowerShellu 5.1 (`&&` tam nefunguje a `npx` blokuje Execution Policy), ať uživatel
   otevře PowerShell 7 nebo Příkazový řádek, přejde do složky `web` a spustí `npx -y netlify-cli@latest login` (a `sites:create`).
   **Nový web bývá „Private“ (ochrana týmu)** – rodina by místo rodinné otázky viděla přihlášení k Netlify a majitel to
   nepozná (je přihlášený). Řekni to uživateli předem; kontrola po nasazení (krok 4) ji pozná. Vypni ji se souhlasem uživatele:
   `npx -y netlify-cli@latest api updateSite --data '{"site_id":"<siteId z web/.netlify/state.json>","body":{"sso_login":false}}'`
   (v administraci: Project configuration → Access & security → Visitor access → Project visibility → Edit visibility → Public).
4. Nasazení: `cd web && npm run nasadit` (můžeš spustit sám; vypíše adresu webu). Na konci se sama spustí kontrola
   `scripts/overit.mjs` (ručně `npm run overit`): otevře web bez přihlášení a pozná rodinnou otázku, ochranu týmu Netlify
   (vypíše, jak ji vypnout) i web bez brány. Skončí-li chybou, oprav to a spusť `npm run overit` znovu.
5. Ověř i sám: otevři adresu **v anonymním okně** → rodinná otázka, po správné odpovědi web.
   Přihlášení zajišťuje Netlify Edge Function `web/netlify/edge-functions/brana.js` (generuje ji export).
Další aktualizace = jen `npm run nasadit`. Vlastní doménu lze nastavit v administraci Netlify.

**Pozor:** „Netlify Drop“ (přetažení složky v prohlížeči) neumí Edge Functions → web by byl bez přihlášení. Nepoužívat.

## Vlastní webhosting (FTP)
Má-li uživatel běžný webhosting (Apache apod.) a chce ho použít, přihlašovací otázka tam nefunguje – bránu umí jen Netlify,
Cloudflare a kontejner. Web proto chrání heslo na hostingu:
1. Uživatel v administraci hostingu zahesluje složku webu (bývá „ochrana adresáře heslem“) a zapne HTTPS – udělá sám, heslo
   nikam nezapisuj. Teprve pak se nahrávají soubory, jinak by web byl chvíli otevřený.
2. Do `web.json` dej `"prihlaseni": {"hosting": true}`. Export a kontrola pak web berou jako neveřejný (ukáže i fotky
   s `verejne: false` a obrázky jen pro osobní použití), takže to nastav, až když heslo opravdu je.
3. `cd web && npm run data -- --nasazeni --hosting && npm run build`. Bez `hosting` nebo `otevreny` skončí chybou, i když je
   vyplněná odpověď na otázku.
4. Obsah `web/dist/` nahraje uživatel přes FTP (Cyberduck, WinSCP). Soubory smazané z webu na hostingu zůstanou, dokud je
   nesmaže i tam.
5. Ověř v anonymním okně, že se web ptá na heslo, a to i na přímé adrese obrázku (`/img/<klíč>.jpg`).

`npm run nasadit`, `nasadit-cloudflare` a `deploy-caprover` samotné `hosting` odmítnou: heslo hostingu tam neplatí.

## Novinky („Co je nového“)
Než nasadíš **větší změnu na web, který už je nasazený**, a projekt nemá `data/novinky.md` ani `"novinky": false`, zeptej se
jednou, jestli uživatel chce na webu stránku „Co je nového“. Při „ne“ zapiš `false` do `web.json`
(`echo false | python3 -I tools/zapis.py web novinky -`) a už se neptej. Při „ano“ (nebo když soubor už je) zapiš novinku
před nasazením:
- **Zapiš,** když přibude stránka (příběh, větev rodu, dům, mapa, skupina fotek), když se stránka výrazně přepracuje, nebo když
  nový nález změní, co o rodu nebo domu víme.
- **Nezapisuj** opravu slova, doplnění pramene ani úpravu vzhledu. Novinky čte člověk, který se vrací; seznam drobností by
  v nich schoval to podstatné.
- Na začátek `data/novinky.md` dej oddíl `## <datum nasazení d. m. rrrr>` s jednou až třemi odrážkami a odkazy na nový obsah
  (`data.md`). Text ukaž uživateli; platí i pro něj `soukromi.md`.

Úvod ukáže nejvýš 3 oddíly z posledních 3 měsíců, počítáno k poslednímu `npm run data`. `/novinky/` je archiv všech.

## Náhled v Claude desktop
Projekt má `.claude/launch.json` – náhled webu v Claude desktop spustí `npm --prefix web run dev` (port 4321). Data se
předtím musí vyexportovat (`cd web && npm run data`). Když náhled nenaběhne (třeba na Windows, kde je `npm` jako `npm.cmd`),
zkus v `launch.json` `"runtimeExecutable": "node"` a `"runtimeArgs": ["web/node_modules/astro/bin/astro.mjs", "dev", "--root", "web"]`
(Astro 7 má spouštěč `astro.mjs`, ne `astro.js`). Server běží jen na tomto počítači – nepřidávej `--host`.

## Vlastní server (pokročilé)
- **Kontejnery jen Podman, ne Docker.** `web/Containerfile` (OCI; build Astro → nginx s `nginx.conf` z `nginx.sablona.conf`)
  na ověřených Red Hat UBI image s pevnou verzí, bez root (UID 1001), port 8080. Postup lokálního spuštění je v `web/PODMAN.md`
  (`podman build -f Containerfile`, `podman run`). Před buildem image vždy `npm run data`. Nikdy nezaváděj `Dockerfile`,
  image `latest`, běh pod root ani `--privileged`.
- CapRover (Container HTTP Port 8080; `captain-definition` ukazuje na `Containerfile`): `npm run deploy-caprover` (vyžaduje nainstalovaný a přihlášený `caprover` CLI).

## Úpravy vzhledu
Styly `web/src/styles/global.css` (barvy v `:root`), rozložení `web/src/layouts/Base.astro`, stránky `web/src/pages/`.
Barvy rodů jsou v `tools/export_web.py` (`LINE_COLORS`) a `tools/fan_chart.py` (`BASE`). Upravuj jen na přání uživatele
a po úpravě zkontroluj web na mobilu i počítači.

Stránka vějíře má výběr „Uprostřed“: výchozí osoba, rodiče a prarodiče (čísla 2–7, jen známí). Jejich vějíře vyrobí
`export_web.py` do `web/public/vejir/<číslo>.svg` (mimo git) a stránka je načte až po výběru. Vzdálenější předek jen
jako plakát (níž).

## Vějíř jako plakát
`python3 -I tools/fan_chart.py vystupy/` → SVG a HTML (a PNG, je-li nainstalovaný Google Chrome, na Windows i Microsoft Edge) k tisku.

Vějíř jiného předka (třeba pro dědečka jako dárek): `python3 -I tools/fan_chart.py vystupy/ --stred 4` dá doprostřed
předka číslo 4 z `data/osoby.py` (2 = otec, 3 = matka, 4 = otcův otec…) a uloží `rodokmen_vejir_4.*`; hlavní plakát
se nepřepíše. Legenda rodů se u jiného středu vynechá (rody jsou pradědečkové výchozí osoby), počet zápisů v podtitulu
je za celý projekt. Manžel nebo jiná rodina takhle nejde, jejich předci v `osoby.py` nejsou – na to je samostatný projekt.

## Aktualizace staršího projektu
Znovu spusť `python3 -I SHARED_DIR/tools/novy_projekt.py <složka projektu>`. Data (`data/`, výřezy) zůstanou. Projekt má
v `.skill_sablona/` kopii šablony `web/` a `tools/`, ze které vznikl (commitovat s projektem), a skript podle ní rozhodne
o každém souboru a vypíše seznam:
- **Přepsáno**: soubor projekt neupravoval, nahradila ho nová verze.
- **Ponecháno**: vlastní úprava, šablona se nezměnila.
- **Sloučeno**: změnila se úprava i šablona, každá jinde; `git merge-file` je spojil. Ověř, že soubor dává smysl.
- **Ke kontrole**: úprava i šablona změnily stejná místa, chybí `git`, soubor přidal projekt i nová šablona, nebo ho
  projekt smazal a šablona změnila. Soubor zůstal, jak byl; nová verze je v `pracovni/zaloha_<datum>/nova_sablona/`
  (u konfliktu sloučení, kdy je `git`, vedle i návrh se značkami `<<<<<<<` jako `.konflikt`). Převezmi změny šablony
  ručně a pak spusť `python3 -I SHARED_DIR/tools/novy_projekt.py <složka projektu> --vyreseno web/src/…` (volbu lze
  opakovat). Jako základ uloží přesně ten návrh, který je v záloze (zapamatovaný v `.skill_sablona/cekajici.json`),
  takže pozdější změny šablony přijdou při další aktualizaci; soubor v projektu nezmění. Bez záznamu uloží aktuální
  verzi šablony a řekne to. Do té doby se soubor hlásí při každé aktualizaci. Do ke kontrole patří i složka na místě
  souboru (nebo naopak) a na Windows a macOS cesty, které se liší jen velikostí písmen; ty skript nezmění.
- **Smazáno v projektu**: soubor projekt smazal a šablona ho nezměnila, zůstane smazaný.
- **Šablona už nemá**: soubor zůstal (skript nic nemaže) a hlásí se při každé aktualizaci. Zkontroluj, jestli ho web
  ještě potřebuje; případně ho smaž ručně a spusť `--vyreseno` s jeho cestou.
- **Přepsáno, původní verze v záloze**: projekt ze starší verze bez `.skill_sablona/`. Upravené soubory nahradila nová
  verze a původní jsou v `pracovni/zaloha_<datum>/puvodni/`; vlastní úpravy z nich převezmi (porovnej soubory).

Odkaz (symlink, junction) ve `web/`, `tools/`, `.skill_sablona/` nebo `pracovni/`, který vede mimo projekt, a odkaz
nebo složku na místě zálohy skript odmítne s hláškou POZOR a soubory za nimi přeskočí (bez zálohy nic nepřepíše).

`web/package-lock.json` (mění ho `npm install`) se neslučuje: změnila-li ho šablona, vezme se nový a starý jde do zálohy.

**Po aktualizaci projdi výpis s uživatelem** (skript řeší jen mechanické případy):
1. **Ke kontrole:** porovnej, co změnila šablona (`.skill_sablona/<soubor>` proti `nova_sablona/<soubor>` v záloze)
   a co projekt (`.skill_sablona/<soubor>` proti souboru v projektu). Uživateli řekni jednou dvěma větami, co je nového
   a co je jeho úprava, navrhni sloučení a po souhlasu ho udělej a spusť `--vyreseno`.
2. **Přepsáno, původní verze v záloze:** porovnej `puvodni/<soubor>` s novou verzí. Jsou-li v ní vlastní úpravy
   (ne jen starší stav šablony), nabídni jejich převzetí do nové verze.
3. **Sloučeno:** prohlédni výsledek (`git diff`), jestli dává smysl.
4. Ve `web/` `npm install` (v sandboxu s `--cache "$TMPDIR/npm-cache"`, viz tabulka výš), `npm run data` a `npm run build`, pak `python3 -I tools/kontrola.py`.
Starou šablonu přihlášení `export_web.py` odmítne s výzvou k aktualizaci.
