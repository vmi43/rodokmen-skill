// Menu labels overridden by page address (web.json → menu.popisky, e.g. {"/zapisy/": "Prameny"}).
// Origin: data.js from dejiny-domu-skill (eb7e19c), without `pojmy` (not adopted).
// Kept free of imports so tests can load it with plain node, without building Astro.

/** Map of page address → label; only non-empty text labels survive, trimmed. Anything else is ignored. */
export function popiskyMenu(menu) {
  const popisky = menu && typeof menu === 'object' ? menu.popisky : null;
  if (!popisky || typeof popisky !== 'object' || Array.isArray(popisky)) return {};
  return Object.fromEntries(Object.entries(popisky)
    .filter(([, v]) => typeof v === 'string' && v.trim())
    .map(([k, v]) => [k, v.trim()]));
}

/** Menu groups with overridden labels; a group is a list of [address, label]. */
export const sPopisky = (groups, menu) => {
  const p = popiskyMenu(menu);
  return groups.map((g) => g.map(([url, label]) => [url, p[url] || label]));
};
