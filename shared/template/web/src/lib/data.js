// Data exported from the research repo by tools/export_web.py (re-run `npm run data` after changes).
import site from '../data/site.json';
import { pojmyMista, velke } from './pojmy.js';

export const { people = {}, families = {}, lines = {}, stats, issues, hypotheses = [], docs, config } = site;
/** Počet rodů slovem pro nadpisy („Osm rodů“). */
export const linesTitle = (n) => (['Žádný rod', 'Jeden rod', 'Dva rody', 'Tři rody', 'Čtyři rody', 'Pět rodů', 'Šest rodů', 'Sedm rodů', 'Osm rodů'][n] ?? `${n} rodů`);
export const root = people[site.root];
/** Je v projektu rodokmen (data/osoby.py) a dějiny domu (data/domy.py)? Podle toho se zapínají stránky a nabídka. */
export const hasPeople = Object.keys(people).length > 0;
export const hasHouses = Object.keys(site.houses ?? {}).length > 0;
// dějiny domu a obce (exportuje je tools/domy_web.py, jen když je data/domy.py)
export const village = site.village ?? { name: '', events: [] };
export const houses = site.houses ?? {};
export const maps = site.maps ?? [];
/** Jak se říká místu webu (web.json → pojmy, viz pojmy.js). */
export const pojmy = pojmyMista(config.pojmy);
export { velke };
export const mapGroups = site.mapGroups ?? {};
export const housePlaces = site.housePlaces ?? [];
export const houseIssues = site.houseIssues ?? [];
export const mainHouse = site.mainHouse ? houses[site.mainHouse] : null;
export const houseList = Object.values(houses).sort((a, b) => a.order - b.order);
// h.part = část obce (pole `cast`), když má obec víc částí se stejnými čísly
export const houseTitle = (h) => `${h.part ? `${h.part} ` : ''}čp. ${h.cp}${h.name ? ` – ${h.name}` : ''}`;
export const houseAddress = (h) => `${h.part || village.name} čp. ${h.cp}`.trim();
export const houseFullTitle = (h) => `${houseAddress(h)}${h.name ? ` – ${h.name}` : ''}`;
export const records = Object.fromEntries(site.records.map((r) => [r.key, r]));
export const recordList = site.records;
export const byK = Object.fromEntries([
  ...Object.values(people).map((p) => [p.k, p]),
  ...Object.entries(site.aliases ?? {}).map(([k, slug]) => [Number(k), people[slug]]),
]);
export const lineByK = Object.fromEntries(Object.values(lines).map((l) => [l.k, l]));

export const href = {
  person: (slug) => `/osoba/${slug}/`,
  family: (id) => `/rodina/${id}/`,
  line: (slug) => `/rod/${slug}/`,
  record: (key) => `/zdroj/${key}/`,
  house: (slug) => `/dum/${slug}/`,
};

/** Sortable number from dates like "12. 5. 1811", "3/1867", "12/1790", "1797". */
export function dateKey(date) {
  const y = (date.match(/\d{4}/) || ['9999'])[0];
  const parts = date.replace(y, '').match(/\d+/g) || [];
  const [d, m] = parts.length >= 2 ? [parts[0], parts[1]] : [0, parts[0] || 0];
  return Number(y) * 10000 + Number(m) * 100 + Number(d);
}

export const genName = (g) =>
  ['výchozí osoba', 'rodiče', 'prarodiče', 'praprarodiče'][g] ?? `${g}. generace (${'pra'.repeat(g - 1)}rodiče)`;

export const statusClass = (st) => ({ doc: 'st-doc', lit: 'st-fam', prob: 'st-prob', fam: 'st-fam', mh: 'st-mh' })[st] ?? 'st-unk';
