// Knockout cup pages from TheSportsDB free API (key 123).
// A cup is a round list, never a table: for each cup we keep the last round played
// and the next round drawn. The page is only rendered when BOTH exist - a knockout
// with one round and nothing after it is a stub, and we do not publish stubs.
// Names for teams use the same map every fixture on the site uses (fetch_arab.mjs),
// so a club is called the same thing on a cup page as on a match page.
// Refreshes at most every 6 hours: 4 calls per cup per refresh.
import fs from 'fs';
import { onBackoff, markBackoff, clearBackoff, writeCache } from './cache.mjs';
const B = 'https://www.thesportsdb.com/api/v1/json/123';
const SEASON = '2026-2027';
const CUPS = {
  '4481': { code: 'EL', ar: 'الدوري الأوروبي', slug: 'europa-league', shape: 'league' },
  '5071': { code: 'ECL', ar: 'دوري المؤتمر الأوروبي', slug: 'conference-league', shape: 'league' },
  '4483': { code: 'CDR', ar: 'كأس ملك إسبانيا', slug: 'copa-del-rey', shape: 'ko' },
  '5185': { code: 'EGYLC', ar: 'كأس الرابطة المصرية', slug: 'egypt-league-cup', shape: 'ko' },
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
let out = { updated: null, cups: {} };
try { out = JSON.parse(fs.readFileSync('cups.json', 'utf8')); } catch {}
// One-off: learn the shape of a Highlightly cup payload before writing the fetcher
// for the Coupe du Trone (MA 700306) and the Egypt Cup (EG 608398). Two matches each,
// stored verbatim in cups.json so the field names are a record, not a guess.
const HK = process.env.HIGHLIGHTLY_KEY;
if (HK && !out.hlProbe) {
  out.hlProbe = {};
  for (const [k, id, season] of [['MA', '700306', 2025], ['EG', '608398', 2026]]) {
    try {
      const r = await fetch(`https://soccer.highlightly.net/matches?leagueId=${id}&season=${season}&limit=2`, { headers: { 'x-rapidapi-key': HK } });
      const j = await r.json().catch(() => ({}));
      out.hlProbe[k] = { id, season, status: r.status, sample: (j.data || []).slice(0, 2) };
      console.log('hlProbe', k, r.status, (j.data || []).length);
    } catch (e) { out.hlProbe[k] = { id, season, error: String(e).slice(0, 80) }; }
    await sleep(1500);
  }
  writeCache('cups.json', out);
}
// Arabic names: the sourced map first (arnames.json, same file the tables use),
// then the fixture map. Latin is a failure state, not a default.
let NAMES = {};
try { NAMES = JSON.parse(fs.readFileSync('arnames.json', 'utf8')); } catch (e) { console.log('arnames err', String(e).slice(0, 60)); }
const srcName = n => (NAMES[n] && NAMES[n].ar) || null;
let AR = [];
try {
  const src = fs.readFileSync('fetch_arab.mjs', 'utf8');
  for (const m of src.matchAll(/\[\s*(\/[^\n]*?\/)\s*,\s*'([^']+)'\s*\]/g)) AR.push([new RegExp(m[1].slice(1, -1)), m[2]]);
} catch (e) { console.log('armap err', String(e).slice(0, 60)); }
const arNameRe = n => { const k = String(n || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); for (const [r, a] of AR) if (r.test(k)) return a; return null; };
// Clubs with no defensible Arabic source stay Latin, even if a loose pattern
// would give them a neighbour's name.
const LATIN_ONLY = new Set(['cr khemis zemamra', 'khemis zemamra']);
const arName = n => (LATIN_ONLY.has(String(n || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()) ? null : (srcName(n) || arNameRe(n)));
// Names are re-applied to every stored cup row on every run, never trusted from
// the snapshot. A cup that stops returning fixtures (a finished season) keeps its
// last rounds, and names frozen at that moment would otherwise never pick up later
// arnames additions. The hash below only decides whether fixtures are refetched.
const relabel = () => {
  let n = 0;
  for (const c of Object.values(out.cups || {})) for (const r of (c || {}).rounds || []) for (const e of r.events || []) {
    const h = arName(e.home) || undefined, a = arName(e.away) || undefined;
    if (e.homeAr !== h || e.awayAr !== a) { e.homeAr = h; e.awayAr = a; n++; }
  }
  return n;
};
const namesHash = (() => {
  try {
    const s = fs.readFileSync('arnames.json', 'utf8');
    let h = 0;
    for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
    return s.length + ':' + h;
  } catch { return 'none'; }
})();
const prevNamesHash = out.namesHash;
out.namesHash = namesHash;
const missingRounds = Object.values(out.cups || {}).some(c => !((c || {}).rounds || []).length);
const relabelled = relabel();
if (out.updated && out.hlCups && !missingRounds && prevNamesHash === namesHash && Date.now() - Date.parse(out.updated) < 6 * 3600e3) {
  if (relabelled) writeCache('cups.json', out);
  console.log('cups fresh, skip; names re-applied to', relabelled, 'rows'); process.exit(0);
}
let calls = 0, LASTERR = '';
const get = async u => {
  for (let i = 0; i < 2; i++) {
    try {
      const r = await fetch(u); calls++;
      const t = await r.text();
      if (r.ok && t[0] === '{') return JSON.parse(t);
      LASTERR = r.status + ' ' + t.slice(0, 40);
    } catch (x) { LASTERR = String(x).slice(0, 60); }
    await sleep(4000);
  }
  return null;
};
const fx = e => ({
  id: e.idEvent, date: e.strTimestamp || e.dateEvent, home: e.strHomeTeam, away: e.strAwayTeam,
  homeAr: arName(e.strHomeTeam) || undefined, awayAr: arName(e.strAwayTeam) || undefined,
  hs: (e.intHomeScore === null || e.intHomeScore === undefined || e.intHomeScore === '') ? null : parseInt(e.intHomeScore, 10),
  as: (e.intAwayScore === null || e.intAwayScore === undefined || e.intAwayScore === '') ? null : parseInt(e.intAwayScore, 10),
  status: e.strStatus || '', round: parseInt(e.intRound || 0, 10) || 0,
});
// Arab cups from Highlightly (free plan). Same rule as the rest: a page exists only
// when there is a round played and a round to come. Dormant otherwise - the Coupe du
// Trone is out of season today, so nothing renders until a new edition appears.
const HLCUPS = [
  { code: 'MACUP', ar: 'كأس العرش', slug: 'coupe-du-trone', id: '700306' },
  { code: 'EGYCUP', ar: 'كأس مصر', slug: 'egypt-cup', id: '608398' },
];
const RLBL = [
  [/round of 128/i, 'دور الـ128'], [/round of 64/i, 'دور الـ64'], [/round of 32/i, 'دور الـ32'],
  [/round of 16/i, 'دور الـ16'], [/quarter/i, 'ربع النهائي'], [/semi/i, 'نصف النهائي'],
  [/^final$/i, 'النهائي'], [/round 1/i, 'الدور الأول'], [/round 2/i, 'الدور الثاني'], [/round 3/i, 'الدور الثالث'],
];
const rlabel = r => { const t = String(r || ''); for (const [re, a] of RLBL) if (re.test(t)) return a; return t; };
const rnum = r => { const t = String(r || '').toLowerCase(); const m = t.match(/(\d+)/); if (m) return parseInt(m[1], 10); if (/semi/.test(t)) return 2; if (/quarter/.test(t)) return 4; if (/^final$/.test(t)) return 1; return 0; };
const HK2 = process.env.HIGHLIGHTLY_KEY;
if (HK2 && !out.hlCups) {
  out.hlCups = {};
  let seasons = {};
  try { seasons = JSON.parse(fs.readFileSync('hlt.json', 'utf8')).cups || {}; } catch {}
  for (const c of HLCUPS) {
    const cc = c.code === 'MACUP' ? 'MA' : 'EG';
    const known = (((seasons[cc] || {}).leagues) || []).find(l => String(l.id) === c.id);
    const season = Math.max(...((known && known.seasons) || []).filter(Boolean), 0) || null;
    if (!season) { out.hlCups[c.code] = { error: 'no season in hlt.json' }; continue; }
    try {
      const r = await fetch(`https://soccer.highlightly.net/matches?leagueId=${c.id}&season=${season}&limit=100`, { headers: { 'x-rapidapi-key': HK2 } });
      const j = await r.json().catch(() => ({}));
      const arr = (j.data || []).filter(x => x.homeTeam && x.awayTeam);
      const byR = {};
      for (const x of arr) { const k = String(x.round || ''); (byR[k] = byR[k] || []).push(x); }
      const rounds = Object.entries(byR).map(([k, evs]) => ({
        round: rnum(k), label: rlabel(k),
        played: evs.every(e => /finished|full time|after/i.test(((e.state || {}).description) || '')),
        events: evs.map(e => {
          const sc = ((e.state || {}).score || {}).current;
          const m = sc ? String(sc).split('-').map(s => parseInt(s.trim(), 10)) : null;
          return { id: e.id, date: e.date, home: e.homeTeam.name, away: e.awayTeam.name,
            homeAr: arName(e.homeTeam.name) || undefined, awayAr: arName(e.awayTeam.name) || undefined,
            hs: m && !isNaN(m[0]) ? m[0] : null, as: m && !isNaN(m[1]) ? m[1] : null,
            status: ((e.state || {}).description) || '' };
        }).sort((a, b) => String(a.date).localeCompare(String(b.date))),
      })).sort((a, b) => b.round - a.round);
      const prevH = out.hlCups[c.code];
      if (rounds.length || !(prevH && (prevH.rounds || []).length)) out.hlCups[c.code] = { ar: c.ar, slug: c.slug, shape: 'ko', season, rounds, updated: new Date().toISOString() };
      else console.log('hlcup', c.code, 'fetch empty, keeping cached rounds');
      console.log('hlcup', c.code, 'season', season, 'rounds', rounds.map(r => r.label + ':' + r.events.length).join(','));
    } catch (e) { out.hlCups[c.code] = { error: String(e).slice(0, 80) }; }
    await sleep(1500);
  }
}
let ok = 0;
out.backoff = out.backoff || {};
for (const [id, meta] of Object.entries(CUPS)) {
  if (onBackoff(out, meta.code, 30)) { console.log(meta.code, 'backoff after an empty or failed fetch'); continue; }
  try {
    const last = await get(`${B}/eventspastleague.php?id=${id}`); await sleep(2000);
    const next = await get(`${B}/eventsnextleague.php?id=${id}`); await sleep(2000);
    const lr = ((last && last.events) || []).map(e => parseInt(e.intRound || 0, 10)).filter(Boolean).sort((a, b) => a - b).pop();
    const nr = ((next && next.events) || []).map(e => parseInt(e.intRound || 0, 10)).filter(Boolean).sort((a, b) => a - b)[0];
    const rounds = [];
    for (const r of [...new Set([lr, nr].filter(Boolean))]) {
      const j = await get(`${B}/eventsround.php?id=${id}&r=${r}&s=${SEASON}`); await sleep(2000);
      const events = ((j && j.events) || []).map(fx).filter(x => x.home && x.away);
      if (events.length) rounds.push({ round: r, events: events.sort((a, b) => String(a.date).localeCompare(String(b.date))) });
    }
    // Never replace good data with an empty result: a rate-limited or failed fetch
    // must leave the last good round list in place (a stale cup page is fine, a
    // vanished one is not - the renderer drops any cup with fewer than two rounds).
    const prev = out.cups[meta.code];
    const hadRounds = prev && (prev.rounds || []).length > 0;
    if (rounds.length || !hadRounds) {
      out.cups[meta.code] = { ar: meta.ar, slug: meta.slug, shape: meta.shape || 'ko', id, lastRound: lr || null, nextRound: nr || null, rounds, updated: new Date().toISOString(), ...(hadRounds && !rounds.length ? { stale: true, lastGood: prev.updated } : {}) };
      clearBackoff(out, meta.code);
    } else { console.log(meta.code, 'fetch empty, keeping', prev.rounds.length, 'cached rounds'); markBackoff(out, meta.code); }
    if (rounds.length) ok++;
    console.log(meta.code, 'last', lr, 'next', nr, 'rounds', rounds.map(r => r.round + ':' + r.events.length).join(','));
  } catch (e) { console.log(meta.code, 'err', String(e).slice(0, 60)); markBackoff(out, meta.code); }
}
// An empty refetch must not delete a page that is already rendered: only a cup
// that came back with rounds replaces the stored one.
for (const [k, v] of Object.entries(out.hlCups || {})) if (!v.error && (v.rounds || []).length) out.cups[k] = v;
console.log('names re-applied to', relabel(), 'rows');
out.updated = new Date().toISOString();
writeCache('cups.json', out);
console.log('cups done calls', calls, 'with data', ok, LASTERR ? 'last err ' + LASTERR : '');
