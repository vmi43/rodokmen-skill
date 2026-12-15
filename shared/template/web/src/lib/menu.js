// Menu labels overridden by page address (web.json → menu.popisky, e.g. {"/zapisy/": "Prameny"})
// and extra menu items for custom pages (web.json → menu.navic).
// Origin: data.js and Base.astro from dejiny-domu-skill (eb7e19c), without `pojmy` (not adopted). Upstream places extra
// items by group number; our number of groups depends on the project, so we use `za` (address of the preceding item).
// Kept free of imports so tests can load it with plain node, without building Astro.

/** Map of page address → label; only non-empty text labels survive, trimmed. Anything else is ignored. */
export function popiskyMenu(menu) {
  const popisky = menu && typeof menu === 'object' ? menu.popisky : null;
  if (!popisky || typeof popisky !== 'object' || Array.isArray(popisky)) return {};
  return Object.fromEntries(Object.entries(popisky)
    .filter(([, v]) => typeof v === 'string' && v.trim())
    .map(([k, v]) => [k, v.trim()]));
}

const text = (v) => (typeof v === 'string' ? v.trim() : '');

/**
 * Menu groups with extra items {url, nazev, za}. An item goes right after the item with address `za`, after other extra
 * items placed there earlier; without `za`, or when no such item exists, it goes to the end of the first group.
 * Incomplete items are ignored here; tools/platnost.py (chyby_menu) reports them and stops the export.
 */
export function sNavic(groups, menu) {
  const out = groups.map((g) => [...g]);
  const navic = Array.isArray(menu?.navic) ? menu.navic : [];
  const placedAfter = new Map();   // address of an extra item → its `za`
  const follows = (url, za) => {
    const seen = new Set();
    for (let u = url; placedAfter.has(u) && !seen.has(u); u = placedAfter.get(u)) {
      if (placedAfter.get(u) === za) return true;
      seen.add(u);
    }
    return false;
  };
  for (const p of navic) {
    const [url, nazev, za] = [text(p?.url), text(p?.nazev), text(p?.za)];
    if (!url || !nazev) continue;
    const g = za && out.find((x) => x.some(([u]) => u === za));
    if (!g) { out[0].push([url, nazev]); continue; }
    let i = g.findIndex(([u]) => u === za) + 1;
    while (i < g.length && follows(g[i][0], za)) i += 1;
    g.splice(i, 0, [url, nazev]);
    placedAfter.set(url, za);
  }
  return out;
}

/** Menu groups with overridden labels; a group is a list of [address, label]. */
export const sPopisky = (groups, menu) => {
  const p = popiskyMenu(menu);
  return groups.map((g) => g.map(([url, label]) => [url, p[url] || label]));
};
