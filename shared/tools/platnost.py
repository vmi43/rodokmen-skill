"""Pravidla platnosti dat domů a map pro export_web.py (a jednou i kontrola.py).

Jen funkce, nic nespouští. Každá vrací text chyby, nebo None, když je hodnota v pořádku.

Původ: převzato z tools/platnost.py projektu dejiny-domu-skill (https://github.com/vzoha/dejiny-domu-skill),
commit bda6028bae08307727a4449931497c9f163ea691. Vynecháno: kontroly kalendářních dat (`nemozna_data`,
`obracene_rozpeti`, `obraceny_interval`; kontrola.py má vlastní). Z eb7e19c: `tvar_odkazu` a cizí server
v `chyba_odkazu` (upstream #62), `chyba_adresy_menu`, `hosting`; `udaje_snimku` a `rozdel_novinky` z export_web.py. `chyby_menu` je naše (pole `za`).
"""

import datetime, math, os, re, unicodedata

BEZPECNY_ODKAZ = re.compile(r"(?i)https?://|/(?!/)|#")   # začátek: web, stránka vlastního webu, kotva


def slugify(text):
    """Adresa stránky domu: bez diakritiky a interpunkce („ev. 3“ → „ev-3“)."""
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def norm_answer(text):
    """Stejná normalizace jako v prihlaseni.html: bez diakritiky, malá písmena, jen a-z0-9."""
    t = unicodedata.normalize("NFD", str(text))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]", "", t)


def heslo_hostingu(prihlaseni):
    """Web chrání heslo, které uživatel nastavil v administraci svého hostingu (prihlaseni.hosting: true). Jen přesné
    true: „false“ v uvozovkách nesmí web prohlásit za chráněný. Je-li zároveň `otevreny`, platí opatrnější otevřený."""
    p = prihlaseni if isinstance(prihlaseni, dict) else {}
    return p.get("hosting") is True and not p.get("otevreny")


def bez_brany(prihlaseni):
    """Web, který uvidí kdokoli: výslovně otevřený, nebo bez odpovědi na přihlašovací otázku (export pak bránu vypne)
    a bez hesla na hostingu. Původ: platnost.py z vzoha/dejiny-domu-skill (eb7e19c)."""
    p = prihlaseni if isinstance(prihlaseni, dict) else {}
    return bool(p.get("otevreny")) or not (norm_answer(str(p.get("odpoved", ""))) or heslo_hostingu(p))


def chyba_hostingu(prihlaseni):
    """prihlaseni.hosting, které neříká jasně, jestli je web chráněný."""
    p = prihlaseni if isinstance(prihlaseni, dict) else {}
    if p.get("hosting") not in (None, True, False):
        return f"prihlaseni.hosting = {p['hosting']!r} – má být true nebo false (bez uvozovek)"
    if p.get("hosting") and p.get("otevreny"):
        return "prihlaseni má otevreny i hosting – web je buď otevřený, nebo za heslem hostingu"
    return None


NOVINKY_NA_UVODU, NOVINKY_DNI = 3, 92


def rozdel_novinky(text, dnes):
    """Text data/novinky.md (`## d. m. rrrr` + odrážky, nejnovější nahoře) → (oddíly na úvod, upozornění).
    Na úvod jdou nejvýš NOVINKY_NA_UVODU oddílů s datem z posledních NOVINKY_DNI dní, v pořadí souboru."""
    nove, upozorneni = [], []
    for oddil in re.split(r"(?m)^(?=## )", text):
        if not oddil.startswith("## "):
            continue
        nadpis = oddil.splitlines()[0][3:].strip()
        m = re.fullmatch(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})", nadpis)
        try:
            datum = datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None
        except ValueError:   # 31. 2.
            datum = None
        if datum is None:
            upozorneni.append(f"nadpis „{nadpis}“ není datum (d. m. rrrr) – na úvod se nedostane")
        elif datum > dnes:
            upozorneni.append(f"datum {nadpis} je v budoucnu – na úvod se nedostane")
        elif (dnes - datum).days <= NOVINKY_DNI and len(nove) < NOVINKY_NA_UVODU:
            nove.append(oddil.rstrip() + "\n")
    return nove, upozorneni


def neverejne_fotky(dokumenty):
    """Klíče fotek (dokumenty.json), které na web bez brány nesmí: `verejne` uvedené a jiné než true.
    Chybějící `verejne` = fotka je vidět (výchozí)."""
    return {str(d.get("img")) for d in dokumenty if isinstance(d, dict) and "verejne" in d and d["verejne"] is not True}


def chyba_odpovedi(login):
    """Odpověď, ze které normalizace nic nenechá („漢字“, „???“): přihlásit by se nešlo a web by vypadal otevřený."""
    odpoved = (login or {}).get("odpoved")
    if odpoved and not norm_answer(odpoved):
        return (f"prihlaseni.odpoved {str(odpoved)[:30]!r} nemá žádné písmeno a–z ani číslici (diakritika a jiná písma"
                " se odstraňují) – zvol odpověď z latinky nebo čísel")
    return None


# Jistota zvlášť od původu údaje (st): přečtené ze snímku může být nejisté čtením i přiřazením k domu.
VYHRADY = {"cteni": "nejisté čtení", "dum": "k domu přiřazeno nejistě"}


def vyhrady(x):
    """Štítky pro web: [„nejisté čtení“, …] podle polí cteni="nejiste" a dum="nejiste"."""
    return [stitek for pole, stitek in VYHRADY.items() if x.get(pole) == "nejiste"]


def chyby_vyhrad(x):
    """(chyby, upozornění) k polím cteni a dum."""
    chyby = [f"pole '{p}' smí být jen \"nejiste\" (nebo chybět), je tam {x[p]!r}"
             for p in VYHRADY if p in x and x[p] != "nejiste"]
    upozorneni = ["dum=\"nejiste\" bez 'note' – napiš, proč se zápis k domu váže jen nejistě"] \
        if x.get("dum") == "nejiste" and not x.get("note") else []
    return chyby, upozorneni


def tvar_odkazu(url):
    """Adresa tak, jak ji čte prohlížeč, než ji rozloží: bez mezer na krajích, bez tabulátorů a konců řádků uvnitř
    a se zpětným lomítkem jako lomítkem. „/\\cizi.cz“ i „/<tab>/cizi.cz“ jsou pro prohlížeč „//cizi.cz“, tedy cizí server."""
    return re.sub(r"[\t\n\r]", "", str(url or "").strip()).replace("\\", "/")


def chyba_odkazu(url):
    """Odkaz na webu smí vést jen na http(s), na stránku webu (/…) nebo na kotvu (#…); javascript:, data: ap. by se
    po kliknutí spustily."""
    tvar = tvar_odkazu(url)   # prázdný odkaz (i jen mezery) web nevykreslí
    if tvar and not BEZPECNY_ODKAZ.match(tvar):
        u = str(url).strip()
        if tvar.startswith("//"):
            return f"odkaz {u[:60]!r} vede na cizí server (prohlížeč ho čte jako {tvar[:60]!r}) – napiš celou adresu https://…"
        return f"odkaz {u[:60]!r} nevede na http(s)://, na stránku webu (/…) ani na kotvu (#…)"
    return None


def chyba_adresy_menu(url):
    """Položka menu.navic vede jen na stránku tohoto webu: /… (ne //…, ne http(s)://, ne #)."""
    tvar = tvar_odkazu(url)
    if tvar.startswith("//"):
        return f"adresa {str(url).strip()[:60]!r} vede na cizí server – položka menu vede jen na stránku tohoto webu (/…)"
    if not tvar.startswith("/"):
        return "adresa musí začínat / (stránka tohoto webu)"
    return None


def chyby_menu(menu):
    """Chyby v menu.navic z web.json: seznam {url, nazev, za}; `za` je adresa položky, za kterou se odkaz zařadí
    (nepovinná). Jestli `za` v menu je, se tu nepozná – adresy menu drží jen Base.astro (src/lib/menu.js → sNavic)."""
    if menu is None:
        return []
    if not isinstance(menu, dict):
        return ["menu musí být objekt, např. {\"navic\": [...]}"]
    navic = menu.get("navic")
    if navic is None:
        return []
    if not isinstance(navic, list):
        return ["menu.navic musí být seznam položek {url, nazev, za}"]
    chyby = []
    for i, p in enumerate(navic, 1):
        if not isinstance(p, dict):
            chyby.append(f"menu.navic {i}. položka musí být objekt {{url, nazev, za}}")
            continue
        kde = f"menu.navic {p.get('nazev') or p.get('url') or f'{i}. položka'}"
        if not isinstance(p.get("nazev"), str) or not p["nazev"].strip():
            chyby.append(f"{kde}: chybí nazev")
        if c := chyba_adresy_menu(p.get("url")):
            chyby.append(f"{kde}: {c}")
        if p.get("za") is not None and (c := chyba_adresy_menu(p["za"])):
            chyby.append(f"{kde}: za: {c}")
    return chyby


# Údaje o snímku z dokumenty.json → klíč pro web (site.json docs[]). Původ: export_web.py z vzoha/dejiny-domu-skill
# (eb7e19c), u nás sdílené s domy_web.py a kontrola.py.
UDAJE_SNIMKU = (("autor", "author"), ("rok", "year"), ("zdroj", "source"), ("url", "url"), ("licence", "licence"),
                ("licence_url", "licenceUrl"))


def udaje_snimku(d):
    """(údaje, chyby): autor, rok, zdroj, odkaz a licence fotky jako oříznutý text, jen neprázdné (bez nich je export
    stejný jako dřív). Odkaz, který neprojde `chyba_odkazu`, v údajích chybí a jeho chyba je v seznamu chyb."""
    udaje, chyby = {}, []
    for pole, klic in UDAJE_SNIMKU:
        s = str(d[pole]).strip() if isinstance(d, dict) and d.get(pole) is not None else ""
        if s and pole in ("url", "licence_url") and (c := chyba_odkazu(s)):
            chyby.append(f"{pole}: {c}")
        elif s:
            udaje[klic] = s
    return udaje, chyby


def galerie_snimku(d):
    """Pole galerie fotky pro components/Fotky.astro, jen vyplněná (bez nich je export stejný jako dřív):
    `skupina` → group, `poradi` → order (číslo), `par` → pair (img druhé fotky dvojice „tehdy – dnes“),
    `"format": "sirka"` → wide. Původ: export_web.py z dejiny-domu-skill (eb7e19c), tam pro všechny fotky vždy."""
    if not isinstance(d, dict):
        return {}
    g = {}
    if str(d.get("skupina") or "").strip():
        g["group"] = str(d["skupina"]).strip()
    if isinstance(d.get("poradi"), (int, float)) and not isinstance(d["poradi"], bool):
        g["order"] = d["poradi"]
    if str(d.get("par") or "").strip():
        g["pair"] = str(d["par"]).strip()
    if d.get("format") == "sirka":
        g["wide"] = True
    return g


def chyby_galerie(dokumenty, skupiny):
    """Upozornění k polím galerie v dokumenty.json: `par` na fotku, která v seznamu není, nebo sama na sebe;
    `skupina`, která není v `web.json` → `galerie.skupiny` (web by ukázal id jako nadpis); `poradi`, které není číslo;
    `format` jiný než `sirka`."""
    imgs = {str(d.get("img")) for d in dokumenty if isinstance(d, dict) and d.get("img")}
    ids = {str(s.get("id")) for s in skupiny if isinstance(s, dict)} if isinstance(skupiny, list) else set()
    chyby = []
    for d in (x for x in dokumenty if isinstance(x, dict)):
        img, par = str(d.get("img")), str(d.get("par") or "").strip()
        if par and par == img:
            chyby.append(f"dokument {img}: par ukazuje sám na sebe – má být img druhé fotky dvojice")
        elif par and par not in imgs:
            chyby.append(f"dokument {img}: par „{par}“ není v dokumenty.json – dvojice „tehdy – dnes“ se neukáže")
        sk = str(d.get("skupina") or "").strip()
        if sk and ids and sk not in ids:
            chyby.append(f"dokument {img}: skupina „{sk}“ není ve web.json → galerie.skupiny – web ji nadepíše „{sk}“")
        if "poradi" in d and (isinstance(d["poradi"], bool) or not isinstance(d["poradi"], (int, float))):
            chyby.append(f"dokument {img}: poradi {d['poradi']!r} má být číslo bez uvozovek – pořadí se nepoužije")
        if "format" in d and d["format"] != "sirka":
            chyby.append(f"dokument {img}: format {d['format']!r} – platí jen \"sirka\" (dvojice na šířku)")
    return chyby


def chyba_polohy(x):
    """lat a lon buď obě chybí, nebo jsou obě čísla v rozsahu. Jen jedna nebo text rozbije export a mapy."""
    lat, lon = x.get("lat"), x.get("lon")
    if lat is None and lon is None:
        return None
    if lat is None or lon is None:
        return f"má jen {'lat' if lon is None else 'lon'} – doplň i {'lon' if lon is None else 'lat'}, nebo smaž obě"
    for nazev, v, mez in (("lat", lat, 90), ("lon", lon, 180)):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or abs(v) > mez:
            return f"{nazev} {v!r} není číslo v rozsahu ±{mez} (zapiš číslo bez uvozovek, např. 49.41)"
    return None


def chyby_adres_domu(klice):
    """Klíče domů, které dají stejnou adresu stránky („12a“ a „12á“, na webu by zůstal jen jeden) nebo žádnou („?“)."""
    podle = {}
    for k in klice:
        podle.setdefault(slugify(k), []).append(str(k))
    return [f"domy {', '.join(ks)}: stejná adresa stránky /dum/{s}/, na webu by zůstal jen jeden – přejmenuj klíč" if s
            else f"dům {', '.join(ks)}: klíč bez písmen a číslic nedá adresu stránky"
            for s, ks in podle.items() if len(ks) > 1 or not s]


def cislo_domu(klic, d):
    """Zobrazené číslo domu: pole `cp`, chybí-li, klíč (klíč = čp. je výchozí zápis)."""
    return str(d.get("cp") or klic)


def chyby_cisel_domu(D):
    """(chyby, upozornění): `cp` a `cast` jen text; dva domy se stejným číslem ve stejné části obce bez období v `cisla`."""
    chyby, podle = [], {}
    for k, d in D.items():
        chyby += [f"dům {k}: pole '{p}' piš jako text (\"12\"), ne {type(d[p]).__name__}"
                  for p in ("cp", "cast") if p in d and not isinstance(d[p], str)]
        podle.setdefault((cislo_domu(k, d), str(d.get("cast") or "")), []).append(k)
    upozorneni = [f"domy {', '.join(map(str, ks))}: stejné čp. {cp}{f' ({cast})' if cast else ''} – jiná část obce? Doplň"
                  " 'cast'. Nový dům na místě starého? Doplň oběma 'cisla' s obdobím (reference/data.md)"
                  for (cp, cast), ks in podle.items() if len(ks) > 1 and not all(D[k].get("cisla") for k in ks)]
    return chyby, upozorneni


def jpeg_rozmery(d):
    """(šířka, výška) z hlavičky JPEG, None když to JPEG není."""
    if d[:3] != b"\xff\xd8\xff":
        return None
    i = 2
    while i + 9 <= len(d) and d[i] == 0xFF:
        znacka, delka = d[i + 1], int.from_bytes(d[i + 2:i + 4], "big")
        if 0xC0 <= znacka <= 0xCF and znacka not in (0xC4, 0xC8, 0xCC):   # SOF: rozměry obrázku
            return int.from_bytes(d[i + 7:i + 9], "big"), int.from_bytes(d[i + 5:i + 7], "big")
        i += 2 + delka
    return None


def rozmery_obrazku(cesta):
    """(šířka, výška) JPEG souboru, None když chybí nebo to JPEG není."""
    try:
        with open(cesta, "rb") as f:
            return jpeg_rozmery(f.read())
    except FileNotFoundError:
        return None


def rozmery_snimku(vyrezy, img):
    """{"w", "h"} výřezu pro prohlížeč fotografií (poměr rámečku na mobilu, components/Fotky.astro); {}, když to JPEG není.
    Původ: export_web.rozmery_snimku z dejiny-domu-skill (eb7e19c), u nás sdílená pro export_web.py i domy_web.py."""
    r = rozmery_obrazku(os.path.join(vyrezy, img + ".jpg"))
    return dict(w=r[0], h=r[1]) if r else {}


def vyrez_sjtsk(bbox):
    """Pole `vyrez` mapy stažené z mapového serveru v S-JTSK (bbox v metrech)."""
    return {"crs": "EPSG:5514", "bbox": [round(v, 1) for v in bbox]}


def chyba_vyrezu(v):
    """Pole `vyrez` mapy: {"crs": "EPSG:5514", "bbox": [x0, y0, x1, y1]}, x0 < x1 a y0 < y1. Chybí = v pořádku."""
    if v is None:
        return None
    b = v.get("bbox") if isinstance(v, dict) else None
    cisla = isinstance(b, list) and len(b) == 4 and all(
        isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c) for c in b)
    if not (cisla and b[0] < b[2] and b[1] < b[3] and isinstance(v.get("crs"), str) and v["crs"]):
        return (f"vyrez {str(v)[:80]!r} má být {{\"crs\": \"EPSG:5514\", \"bbox\": [x0, y0, x1, y1]}}"
                " s x0 < x1 a y0 < y1 (vypíše ho cuzk_archiv.py mapa, ipr_praha.py ho zapíše sám)")
    return None


def skupiny_map(mapy):
    """{skupina: [mapy]} jen se dvěma a více mapami – jedna mapa nemá s čím se porovnat."""
    podle = {}
    for m in mapy:
        if m.get("skupina"):
            podle.setdefault(m["skupina"], []).append(m)
    return {g: ms for g, ms in podle.items() if len(ms) > 1}


PRESNOST_VYREZU = 0.01   # rohy a poměr stran smí ujet o 1 % šířky výřezu (3 m u 300 m)


def proc_neprolinat(mapy, vyrezy):
    """Proč mapy jedné skupiny nejde prolínat (web je dá vedle sebe), None = jde.

    mapy mají platný nebo chybějící `vyrez`, vyrezy = složka s obrázky map pro web.
    Stejný výřez je jen předpoklad: mapa může mít polohové chyby nebo zachycovat plán místo skutečnosti.
    """
    bez = [m["img"] for m in mapy if not m.get("vyrez")]
    if bez:
        return f"bez pole 'vyrez': {', '.join(bez)}"
    vzor = mapy[0]["vyrez"]["bbox"]
    tolerance = PRESNOST_VYREZU * (vzor[2] - vzor[0])
    for m in mapy:
        v = m["vyrez"]
        if v["crs"] != mapy[0]["vyrez"]["crs"] or any(abs(a - b) > tolerance for a, b in zip(v["bbox"], vzor)):
            return f"{m['img']} má jiný výřez než {mapy[0]['img']}"
        r = rozmery_obrazku(os.path.join(vyrezy, m["img"] + ".jpg"))
        pomer_vyrezu = (v["bbox"][2] - v["bbox"][0]) / (v["bbox"][3] - v["bbox"][1])
        if r and abs(r[0] / r[1] / pomer_vyrezu - 1) > PRESNOST_VYREZU:
            return f"{m['img']}: obrázek {r[0]}×{r[1]} px nemá poměr stran výřezu (oříznutý?)"
    return None
