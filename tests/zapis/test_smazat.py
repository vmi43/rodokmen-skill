"""Test zapis.py --smazat – smazání chybného zápisu z dat, offline v dočasném projektu.

Z kořene repozitáře:
  python3 -I tests/zapis/test_smazat.py shared/tools
Ověřuje: položka zmizí ze zaznamy, prepisy a zvyrazneni a zbytek souborů zůstane doslova (první, prostřední i jediná
položka), výřezy se přesunou do pracovni/smazano_<datum>/, citace v osoby.py nebo textu webu mazání zastaví, zmínka
v deníku se jen ohlásí, neznámý klíč skončí chybou. Původ funkce: sarsonj/rodokmen-skill PR #89 (upstream #54).
"""
import json, os, shutil, subprocess, sys, tempfile, time

TOOLS = os.path.abspath(sys.argv[1])
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:800]}", flush=True)


ZAZNAMY = [{"klic": "a_prvni", "cs": "první"}, {"klic": "b_omyl", "cs": "cizí rodina"}, {"klic": "c_treti", "cs": "třetí"}]
PREPISY = {"b_omyl": {"orig": "Joannes", "cs": "Jan"}, "c_treti": {"orig": "Maria", "cs": "Marie"}}
ZVYRAZNENI = {"b_omyl": {"boxes": [[0.1, 0.1, 0.5, 0.2]], "status": "ok", "note": ""}}

d = tempfile.mkdtemp()
try:
    shutil.copytree(TOOLS, os.path.join(d, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
    data = os.path.join(d, "data")
    os.makedirs(data)
    open(os.path.join(data, "STAV.md"), "w").write("# Stav\n")

    def uloz(nazev, obj):
        with open(os.path.join(data, nazev), "w", encoding="utf-8", newline="\n") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
            f.write("\n")

    def cti(nazev):
        return open(os.path.join(data, nazev), encoding="utf-8").read()

    def run(*a):
        r = subprocess.run([sys.executable, "-I", os.path.join(d, "tools", "zapis.py"), *a], cwd=d,
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        return r.returncode, r.stdout + r.stderr

    uloz("zaznamy.json", ZAZNAMY)
    uloz("prepisy.json", PREPISY)
    uloz("zvyrazneni.json", ZVYRAZNENI)
    open(os.path.join(data, "osoby.py"), "w", encoding="utf-8").write('P = {1: dict(n="Jan", r=["b_omyl"])}\nSIDE = []\n')
    open(os.path.join(data, "research_log.md"), "w", encoding="utf-8").write("| 1 | b_omyl prohlédnut |\n")
    for slozka in ("vyrezy", "zdroje"):
        os.makedirs(os.path.join(d, slozka))
        open(os.path.join(d, slozka, "b_omyl.jpg"), "wb").write(b"jpg")
    pred = {n: cti(n) for n in ("zaznamy.json", "prepisy.json", "zvyrazneni.json")}

    rc, out = run("--smazat", "b_omyl")
    check("citace v osoby.py mazání zastaví a nic nezmění",
          rc != 0 and "data/osoby.py" in out and all(cti(n) == t for n, t in pred.items())
          and os.path.exists(os.path.join(d, "vyrezy", "b_omyl.jpg")), out)

    open(os.path.join(data, "osoby.py"), "w", encoding="utf-8").write('P = {1: dict(n="Jan", r=[])}\nSIDE = []\n')
    open(os.path.join(data, "zajimavosti.md"), "w", encoding="utf-8").write("Viz [zápis](/zdroj/b_omyl/).\n")
    rc, out = run("--smazat", "b_omyl")
    check("citace v zajimavosti.md (web) mazání zastaví", rc != 0 and "data/zajimavosti.md" in out, out)
    os.remove(os.path.join(data, "zajimavosti.md"))

    rc, out = run("--smazat", "b_omyl")
    z = json.loads(cti("zaznamy.json"))
    check("prostřední položka zmizí ze zaznamy, ostatní zůstanou", rc == 0 and [x["klic"] for x in z] == ["a_prvni", "c_treti"], out)
    ocek = json.dumps([ZAZNAMY[0], ZAZNAMY[2]], ensure_ascii=False, indent=1) + "\n"
    check("zaznamy.json: zbytek souboru doslova", cti("zaznamy.json") == ocek, repr(cti("zaznamy.json")))
    ocek = json.dumps({"c_treti": PREPISY["c_treti"]}, ensure_ascii=False, indent=1) + "\n"
    check("prepisy.json: první položka slovníku pryč, zbytek doslova", cti("prepisy.json") == ocek, repr(cti("prepisy.json")))
    check("zvyrazneni.json: jediná položka pryč → prázdný slovník", json.loads(cti("zvyrazneni.json")) == {},
          repr(cti("zvyrazneni.json")))
    kam = os.path.join(d, "pracovni", "smazano_" + time.strftime("%Y%m%d"))
    check("výřezy přesunuté do pracovni/smazano_<datum>/",
          all(os.path.exists(os.path.join(kam, s, "b_omyl.jpg")) and not os.path.exists(os.path.join(d, s, "b_omyl.jpg"))
              for s in ("vyrezy", "zdroje")), out)
    check("zmínka v deníku se jen ohlásí", "data/research_log.md" in out, out)

    rc, out = run("--smazat", "x_neni")
    check("neznámý klíč: chyba, ne traceback", rc != 0 and "v datech není" in out and "Traceback" not in out, out)

    rc, out = run("--smazat", "c_treti")
    check("poslední položka ze zaznamy i prepisy", rc == 0 and [x["klic"] for x in json.loads(cti("zaznamy.json"))] == ["a_prvni"]
          and json.loads(cti("prepisy.json")) == {}, out)
    rc, out = run("--smazat")
    check("bez klíče: nápověda", rc != 0 and "--smazat <klíč" in out, out)
finally:
    shutil.rmtree(d, ignore_errors=True)

print(f"\n{sum(vysledky)}/{len(vysledky)} v pořádku")
sys.exit(0 if all(vysledky) else 1)
