// Links written as [text](https://…) inside a plain-text field (the `zdroj` of a timeline event).
// Origin: odkazyVTextu from data.js of dejiny-domu-skill (eb7e19c), moved to its own file.
// Kept free of imports so tests can load it with plain node, without building Astro.

/**
 * Text split into pieces: a link [text](https://…) → { text, href }, the rest → { text }.
 * Only http(s), so the data can put nothing but a link on the page; any other notation stays as literal text.
 */
export function odkazyVTextu(text) {
  const s = String(text ?? ''), kusy = [];
  let konec = 0;
  for (const m of s.matchAll(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g)) {
    if (m.index > konec) kusy.push({ text: s.slice(konec, m.index) });
    kusy.push({ text: m[1], href: m[2] });
    konec = m.index + m[0].length;
  }
  if (konec < s.length) kusy.push({ text: s.slice(konec) });
  return kusy;
}
