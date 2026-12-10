"""SOA Praha (eBadatelna) and the new AHMP catalogue stay closed to scripts. Without network.

Checked on 2026-12-10 (docs/decisions.md, "… skupina 2: AHMP a SOA Praha zůstávají zakázané"): eBadatelna answers our
User-Agent with 403 even for robots.txt; digi.ahmp.cz and digi-images.ahmp.cz have robots.txt "User-agent: * /
Disallow: /". Upstream (vzoha/dejiny-domu-skill eb7e19c) lets scripts search eBadatelna and download from
digi-images.ahmp.cz; this test keeps a later upstream merge from opening them silently.

slusne.pockej() must stop every such URL before any request (Zastaveno, exit code 3), and podminky.json must agree.

Z kořene repozitáře:  python3 -I tests/podminky/test_zakazy_archivu.py
Jiný kořen (ověření opačným směrem):  python3 -I tests/podminky/test_zakazy_archivu.py <kořen>
"""
import contextlib, io, json, os, sys, tempfile

KOREN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(KOREN, "shared", "tools")
sys.path.insert(0, TOOLS)
os.environ["SLUSNE_STAV"] = tempfile.mkdtemp(prefix="zakazy_stav_")   # brzda nesmí sahat na stav skutečných dotazů
import slusne  # noqa: E402

vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:500]}", flush=True)


ADRESY = [
    "https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/8084",   # hledání a obsah knihy (upstream povoluje)
    "https://ebadatelna.soapraha.cz/d/11269/40",                         # snímek matriky
    "https://ebadatelna.soapraha.cz/a/1349/2",                           # snímek archiválie
    "https://ebadatelna.soapraha.cz/robots.txt",
    "https://digi.ahmp.cz/pragapublica/permalink/9A79C81088C94C9DBEA2FC6758FD08E7/1",
    "https://digi-images.ahmp.cz/ximage/ahmp/zoomify/cz/archives/CZ-321100010/1/dao/images/x.jpg",  # upstream povoluje
    "https://digi-images.ahmp.cz/ximage/ahmp/zoomify/cz/archives/CZ-321100010/1/dao/images/x/TileGroup0/0-0-0.jpg",
]

for url in ADRESY:
    zastaveno, kod = False, None
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            slusne.pockej(url)
        except SystemExit as e:   # Zastaveno dědí ze SystemExit
            zastaveno, kod = True, e.code
    check(f"brzda zastaví {url}", zastaveno and kod == slusne.KOD, f"zastaveno={zastaveno}, kód={kod}")

portaly = json.load(open(os.path.join(TOOLS, "podminky.json"), encoding="utf-8"))["portaly"]
for host in ("ebadatelna.soapraha.cz", "digi.ahmp.cz", "digi-images.ahmp.cz"):
    p = portaly.get(host, {})
    check(f"podminky.json: {host} bez dotazů i obrázků", p and not p.get("dotazy") and not p.get("obrazky")
          and not p.get("vyjimky"), p)

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
