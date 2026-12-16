"""Front matter of every skills/*/SKILL.md must be valid YAML. Without network.

An unquoted value containing ": " or " #" breaks YAML (e.g. "Spouštěcí fráze: …" in description);
Claude Code tolerates it, but `npx skills` and skill catalogues then don't find the skill.
PyYAML is not required: without it the test checks the YAML rules for one-line plain scalars itself.

Z kořene repozitáře:  python3 -I tests/podminky/test_skill_md.py
Jiný kořen (ověření opačným směrem):  python3 -I tests/podminky/test_skill_md.py <kořen>
"""
import glob, os, re, sys

KOREN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
vysledky = []


def check(nazev, ok, detail=""):
    vysledky.append(bool(ok))
    print(f"[{'OK ' if ok else 'CHYBA'}] {nazev}{'' if ok else '  ' + str(detail)[:500]}", flush=True)


def hlavicka(text):
    radky = text.split("\n")
    if not radky or radky[0].strip() != "---":
        return None
    for i, r in enumerate(radky[1:], 1):
        if r.strip() == "---":
            return radky[1:i]
    return None


# YAML plain scalar: must not start with an indicator, must not contain ": " or " #", must not end with ":".
ZACATEK = set("-?:,[]{}#&*!|>'\"%@`")


def chyby_plain(hodnota):
    if not hodnota:
        return []
    if hodnota[0] in "'\"":
        return []  # quoted scalar, left to PyYAML if present
    chyby = []
    if hodnota[0] in ZACATEK:
        chyby.append(f"začíná znakem {hodnota[0]!r}")
    for vzor in (": ", " #"):
        k = hodnota.find(vzor)
        if k >= 0:
            chyby.append(f"obsahuje {vzor!r} u „…{hodnota[max(0, k - 30):k + 10]}…“")
    if hodnota.endswith(":"):
        chyby.append("končí dvojtečkou")
    return chyby


def parsuj(radky):
    """Minimal parser for flat `key: value` front matter. Returns (dict, errors)."""
    data, chyby = {}, []
    for r in radky:
        if not r.strip() or r.lstrip().startswith("#"):
            continue
        if r[0] in " \t":
            chyby.append(f"odsazený řádek (víceřádkové hodnoty test nečte): {r[:60]!r}")
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):(?: (.*))?$", r)
        if not m:
            chyby.append(f"řádek není „klíč: hodnota“: {r[:60]!r}")
            continue
        klic, hodnota = m.group(1), (m.group(2) or "").strip()
        chyby += [f"{klic}: {c}" for c in chyby_plain(hodnota)]
        data[klic] = hodnota
    return data, chyby


soubory = sorted(glob.glob(os.path.join(KOREN, "skills", "*", "SKILL.md")))
check("nalezeny SKILL.md ve skills/*/", len(soubory) >= 2, soubory)

try:
    import yaml
except ImportError:
    yaml = None
    print("[INFO] PyYAML chybí – kontroluji pravidla pro jednořádkové hodnoty sám", flush=True)

for f in soubory:
    jmeno = os.path.basename(os.path.dirname(f))
    radky = hlavicka(open(f, encoding="utf-8").read())
    check(f"{jmeno}: má front matter mezi ---", radky is not None)
    if radky is None:
        continue
    data, chyby = parsuj(radky)
    check(f"{jmeno}: front matter je platný YAML", not chyby, "; ".join(chyby))
    check(f"{jmeno}: name odpovídá složce", data.get("name") == jmeno, data.get("name"))
    check(f"{jmeno}: description není prázdný", bool(data.get("description")))
    if yaml:
        try:
            y = yaml.safe_load("\n".join(radky))
            check(f"{jmeno}: yaml.safe_load", isinstance(y, dict) and y.get("name") == jmeno, y)
        except yaml.YAMLError as e:
            check(f"{jmeno}: yaml.safe_load", False, e)

# The checker itself must catch the original bug and accept the fix.
_, c = parsuj(["description: Pro lidi. Spouštěcí fráze: „rodokmen“"])
check("kontrola zachytí dvojtečku v hodnotě", bool(c))
_, c = parsuj(["description: Pro lidi. Spouštěcí fráze – „rodokmen“, „čp.“"])
check("kontrola propustí pomlčku a uvozovky „“", not c, c)

print(f"\n{sum(vysledky)}/{len(vysledky)} OK", flush=True)
sys.exit(0 if all(vysledky) else 1)
