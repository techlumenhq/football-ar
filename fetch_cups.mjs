// Knockout cup pages from TheSportsDB free API (key 123).
// A cup is a round list, never a table: for each cup we keep the last round played
// and the next round drawn. The page is only rendered when BOTH exist - a knockout
// with one round and nothing after it is a stub, and we do not publish stubs.
// Names for teams use the same map every fixture on the site uses (fetch_arab.mjs),
// so a club is called the same thing on a cup page as on a match page.
// Refreshes at most every 6 hours: 4 calls per cup per refresh.
import fs from 'fs';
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
  fs.writeFileSync('cups.json', JSON.stringify(out));
}
if (out.updated && Date.now() - Date.parse(out.updated) < 6 * 3600e3) {
  console.log('cups fresh, skip'); process.exit(0);
}
let AR = [];
try {
  const src = fs.readFileSync('fetch_arab.mjs', 'utf8');
  for (const m of src.matchAll(/\[\s*(\/[^\n]*?\/)\s*,\s*'([^']+)'\s*\]/g)) AR.push([new RegExp(m[1].slice(1, -1)), m[2]]);
} catch (e) { console.log('armap err', String(e).slice(0, 60)); }
const arName = n => { const k = String(n || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); for (const [r, a] of AR) if (r.test(k)) return a; return null; };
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
let ok = 0;
for (const [id, meta] of Object.entries(CUPS)) {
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
    out.cups[meta.code] = { ar: meta.ar, slug: meta.slug, shape: meta.shape || 'ko', id, lastRound: lr || null, nextRound: nr || null, rounds, updated: new Date().toISOString() };
    if (rounds.length) ok++;
    console.log(meta.code, 'last', lr, 'next', nr, 'rounds', rounds.map(r => r.round + ':' + r.events.length).join(','));
  } catch (e) { console.log(meta.code, 'err', String(e).slice(0, 60)); }
}
out.updated = new Date().toISOString();
fs.writeFileSync('cups.json', JSON.stringify(out));
console.log('cups done calls', calls, 'with data', ok, LASTERR ? 'last err ' + LASTERR : '');
