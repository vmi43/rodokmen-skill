# Projekt rodokmenu

Tohle je projekt rodokmenu vedený skillem **rodokmen**. Na začátku každé konverzace:
1. Načti skill `rodokmen` (pokud ještě není načtený).
2. Přečti `data/STAV.md` – stav, pravidla a co je rozpracované – a konec `data/research_log.md`.
3. Pokračuj tam, kde se skončilo. Komunikuj česky, stručně a srozumitelně pro člověka bez zkušeností s genealogií a programováním.
4. Síť na weby archivů jen přes brzdu `tools/slusne.py` (vlastní skripty, curl), i v zadání pomocníků – viz skill, „Šetrně k archivům“.
5. Co by šlo ve skillu zlepšit (chyby nástrojů, nové archivy, nápady), zapisuj do `poznamky_pro_skill.md` – viz skill, sekce „Poznámky pro správce skillu“.

**Výjimka – jen přepis rejstříků do indexu:** skill ani konec deníku nenačítej (šetří to kontext). Stačí `data/STAV.md`, postup
v `todo.md` a nápověda `python3 -I tools/indexy.py --help`; není-li postup v `todo.md`, přečti ze skillu jen `reference/matriky.md`
→ „Index knihy“. Brzda z bodu 4 platí dál: po hlášce „zastavený“ skonči, neopakuj to a neobcházej. Jakmile se má číst nebo
ukládat zápis z knihy, hledat předek nebo stavět web, skill načti.
