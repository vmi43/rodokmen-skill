// What the place of the web is called (web.json → pojmy), e.g. {"misto": "osada", "misto_2": "osady", "stred": "kapličky"}.
// Origin: data.js from dejiny-domu-skill (eb7e19c). Our change: `misto` and `misto_2` count only when both are filled in,
// so a half-filled setting cannot mix two words on one web; tools/kontrola.py warns about it.
// Kept free of imports so tests can load it with plain node, without building Astro.

const text = (v) => (typeof v === 'string' ? v.trim() : '');

/** First letter in upper case („osada“ → „Osada“). */
export const velke = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/**
 * misto = nominative, misto_2 = genitive, stred = genitive after „… od“ in distances on the map.
 * vlastni = the project set its own word; pages then use sentences that need only these two cases.
 * Without a setting: obec / obce / návsi.
 */
export function pojmyMista(nastaveni) {
  const [misto, misto_2, stred] = [text(nastaveni?.misto), text(nastaveni?.misto_2), text(nastaveni?.stred)];
  const vlastni = !!(misto && misto_2);
  return vlastni ? { misto, misto_2, stred: stred || `středu ${misto_2}`, vlastni }
    : { misto: 'obec', misto_2: 'obce', stred: stred || 'návsi', vlastni };
}
