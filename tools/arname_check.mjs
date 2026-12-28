// Weekly Arabic-name check for the club names the feeds actually serve.
// Reads the live data.json and the two name sources in this repo, then prints:
//   1. clubs whose Arabic name is still the Latin name (a failure state, never a
//      transliteration: a Latin name is a small blemish, a wrong Arabic name is a
//      correction with our name on it);
//   2. names that match more than one fallback pattern with different results, where
//      array order is the only thing keeping the right club right;
//   3. short fallback patterns that match inside a longer word, the shape that once
//      printed the wrong club and looked correct.
// Usage: node tools/arname_check.mjs [path-to-data.json]
import fs from 'fs';

const dataPath = process.argv[2] || 'data.json';
const src = fs.readFileSync('fetch_arab.mjs', 'utf8');
const start = src.indexOf('const AR=[');
const end = src.indexOf('];', start);
if (start < 0 || end < 0) { console.error('could not find the AR pattern list in fetch_arab.mjs'); process.exit(2); }
const AR = eval(src.slice(start + 'const AR='.length, end + 1));
// Two entries in that list are held in place by ORDER, not by the pattern itself:
// /dundee united/ must stay above /dundee/ and /ghazl/ above /mahalla/, or "Dundee
// United" prints as Dundee and "Ghazl El Mahalla" prints as Baladeyet El Mahalla,
// renaming two clubs with no error anywhere. Do not reorder the array without
// running this check: it prints those overlaps on every run.
const LATIN_ONLY = new Set(['cr khemis zemamra', 'khemis zemamra']);
const norm = n => String(n || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const arName = n => { const k = norm(n); if (LATIN_ONLY.has(k)) return null; for (const [r, a] of AR) if (r.test(k)) return a; return null; };

// ar.json is the dictionary localize.py actually applies; arnames.json is the
// provenance registry (Arabic + source + checked date) for the entries we verified.
let dict = {};
try { dict = JSON.parse(fs.readFileSync('ar.json', 'utf8')); } catch {}
let provenance = {};
try { provenance = JSON.parse(fs.readFileSync('arnames.json', 'utf8')); } catch {}
const feed = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
const names = new Set();
for (const m of feed.matches || []) { if (m.home) names.add(m.home); if (m.away) names.add(m.away); }

const stillLatin = [], overlaps = [], fragments = [];
for (const name of names) {
  // What the site will actually print: ar.json first (localize.py), then the
  // fallback pattern list, then the Latin name itself.
  const shown = dict[name] || arName(name) || name;
  if (shown === name) stillLatin.push(name);
  const k = norm(name);
  const hits = AR.filter(([r]) => r.test(k)).map(([r, a]) => [String(r), a]);
  if (new Set(hits.map(h => h[1])).size > 1) overlaps.push([name, hits.map(h => h[1])]);
  for (const [rs, ar] of hits) {
    const body = rs.replace(/^\/|\/[a-z]*$/g, '');
    let re; try { re = new RegExp(body); } catch { continue; }
    const mm = k.match(re);
    if (!mm) continue;
    const i = mm.index, frag = mm[0];
    const before = i > 0 ? k[i - 1] : ' ';
    const after = i + frag.length < k.length ? k[i + frag.length] : ' ';
    if (/[a-z0-9]/.test(before) || /[a-z0-9]/.test(after)) fragments.push([name, rs, frag, ar]);
  }
}

console.log('clubs in the feed:', names.size);
console.log('still Latin (' + stillLatin.length + '):');
for (const n of stillLatin.sort()) console.log('   ', n);
console.log('names matching several patterns with different results (' + overlaps.length + '):');
for (const [n, h] of overlaps) console.log('   ', n, '->', h.join(' / '));
const noProv = [...names].filter(n => dict[n] && !provenance[n]).length;
console.log('named but without a provenance entry in arnames.json:', noProv);
console.log('unbounded short-pattern matches (' + fragments.length + '):');
for (const f of fragments) console.log('   ', f.join(' | '));
process.exit(stillLatin.length ? 1 : 0);
