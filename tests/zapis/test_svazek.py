"""Test: příkaz „svazek“ nástrojů archivů změní v data/svazky.json jen svou položku (přes zapis.py), zbytek souboru
nechá doslova – dřív ho přepsal celý vlastním json.dump (jiné odsazení a pořadí = celý soubor změněný v historii).
Pole, která uživatel ke svazku doplnil ručně (např. podrobný seznam obcí), opakované volání zachová.

Z kořene repozitáře:
  python3 -I tests/zapis/test_svazek.py shared/tools
Na archiv nechodí: popis knihy Porta fontium se nahradí pevnými daty. Původ: sarsonj/rodokmen-skill PR #189.
"""
import contextlib, io, json, os, shutil, sys, tempfile

TOOLS = os.path.abspath(sys.argv[1])
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:600]}", flush=True)


tmp = tempfile.mkdtemp(prefix="rodokmen_zapis_")
try:
    shutil.copytree(TOOLS, os.path.join(tmp, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
    os.makedirs(os.path.join(tmp, "data"))
    open(os.path.join(tmp, "data", "STAV.md"), "w").write("# Stav\n")   # zapis.py jinak odmítne běžet mimo projekt
    sys.path.insert(0, os.path.join(tmp, "tools"))
    import portafontium as pf  # noqa: E402
    import ebadatelna as eb  # noqa: E402

    cesta = os.path.join(tmp, "data", "svazky.json")
    # vlastní formát uživatele: odsazení 2, ručně psaná položka – nástroj ho nesmí přeformátovat
    puvodni = ('{\n  "abc12345": {"archiv": "SOA Zámrsk", "portal": "ARON", "svazek": "N Horní Lhota 1800–1850"},\n'
               '  "rucni": {\n    "archiv": "Jiný archiv",\n    "svazek": "O Dolní Lhota"\n  }\n}\n')
    open(cesta, "w", encoding="utf-8", newline="\n").write(puvodni)

    pf.info = lambda kniha: (kniha, {"Signatura": "1", "Typ": "N", "Místo": "Horní Lhota"}, [1, 2, 3], None)

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        pf.svazek("horni-lhota-01", jen_vypsat=True)
    check("„vypis“ nic nezapíše", open(cesta, encoding="utf-8").read() == puvodni)
    check("„vypis“ ukáže položku", "pf_horni-lhota-01" in out.getvalue() and '"snimku": 3' in out.getvalue(), out.getvalue())

    with contextlib.redirect_stdout(io.StringIO()):
        pf.svazek("horni-lhota-01")
    text = open(cesta, encoding="utf-8").read()
    data = json.loads(text)
    check("položka přidána", data.get("pf_horni-lhota-01", {}).get("snimku") == 3, data)
    check("ostatní položky doslova beze změny", text.startswith(puvodni.rstrip()[:-2].rstrip()), text)

    # uživatel ke svazku ručně doplní pole; opakované volání položku nahradí, nezdvojí a pole nesmaže
    import zapis  # noqa: E402
    zapis.zapis("svazky", "pf_horni-lhota-01", {"obce": ["Horní Lhota", "Dolní Lhota"]}, sloucit=True)
    pf.info = lambda kniha: (kniha, {"Signatura": "1", "Typ": "N", "Místo": "Horní Lhota"}, [1, 2, 3, 4], None)
    with contextlib.redirect_stdout(io.StringIO()):
        pf.svazek("horni-lhota-01")
    text2 = open(cesta, encoding="utf-8").read()
    p = json.loads(text2)["pf_horni-lhota-01"]
    check("opakované volání položku nahradí", text2.count("pf_horni-lhota-01") == 1 and p["snimku"] == 4, text2)
    check("ručně doplněné pole zůstane", p.get("obce") == ["Horní Lhota", "Dolní Lhota"], p)
    check("ruční položka pořád ve vlastním formátu", '"rucni": {\n    "archiv": "Jiný archiv"' in text2, text2)

    # eBadatelna jde stejnou cestou
    with contextlib.redirect_stdout(io.StringIO()):
        eb.zapis_svazek("ebad_7", {"archiv": "SOA Litoměřice", "portal": "eBadatelna", "svazek": "N 1", "snimku": 9})
    text3 = open(cesta, encoding="utf-8").read()
    check("eBadatelna: položka přidána, zbytek doslova",
          json.loads(text3).get("ebad_7", {}).get("snimku") == 9 and text3.startswith(text2.rstrip()[:-2].rstrip()), text3)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{sum(vysledky)} z {len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
