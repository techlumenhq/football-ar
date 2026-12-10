// Round completion for TheSportsDB leagues (free API, key 123).
// Problem: eventsday.php returns at most 3 events per league-day, so a
// single-matchday round (Europa League: 18 games on one day) only ever
// shows 3 matches. eventsround.php returns the WHOLE round (verified
// 2026-12-10: EL r6 = 18, ECL r6 = 18, Eredivisie r16 = 9,
// Championship r21 = 12, Scottish r18 = 6, Greek r14 = 7,
// Belgian r14 = 9, Primeira r14 = 9).
//
// This script runs BEFORE fetch_arab.mjs in the refresh workflow. It reads
// the arab.json cache, derives each league's current round (max intRound
// among cached events), fetches that whole round, and merges the matches
// into the cache. fetch_arab.mjs then merges the cache into data.json with
// fresh live minutes from the livescore feed, exactly as it does for
// eventsday matches. Never fails the build: any error exits 0.
import fs from 'fs';
const B = 'https://www.thesportsdb.com/api/v1/json/123';
const SEASON = '2026-2027';
const sleep = ms => new Promise(r => setTimeout(r, ms));
let LASTERR = '';
const get = async u => {
  for (let i = 0; i < 2; i++) {
    try {
      const r = await fetch(u);
      const t = await r.text();
      if (r.ok && t[0] === '{') return JSON.parse(t);
      LASTERR = r.status + ' ' + t.slice(0, 40);
    } catch (x) { LASTERR = String(x).slice(0, 60); }
    await sleep(4000);
  }
  return null;
};
// League list: single source of truth is the LG map in fetch_arab.mjs.
// Parse it at runtime; fall back to the hardcoded list if parsing fails.
const FALLBACK = {
  '4668': ['SPL', 'الدوري السعودي للمحترفين'],
  '4829': ['EGY', 'الدوري المصري الممتاز'],
  '4678': ['UAE', 'دوري الإمارات للمحترفين'],
  '4520': ['MAR', 'البطولة الاحترافية المغربية'],
  '4720': ['CAFCL', 'دوري أبطال إفريقيا'],
  '5057': ['CAFCC', 'كأس الكونفدرالية الأفريقية'],
  '4481': ['EL', 'الدوري الأوروبي'],
  '4329': ['CHA', 'دوري البطولة الإنجليزية'],
  '4330': ['SCO', 'الدوري الاسكتلندي الممتاز'],
  '4336': ['GRE', 'الدوري اليوناني الممتاز'],
  '4337': ['ERE', 'الدوري الهولندي الممتاز'],
  '4338': ['BEL', 'الدوري البلجيكي للمحترفين'],
  '4344': ['POR', 'الدوري البرتغالي الممتاز'],
  '5071': ['ECL', 'دوري المؤتمر الأوروبي'],
};
let LG = {};
try {
  const src = fs.readFileSync('fetch_arab.mjs', 'utf8');
  for (const m of src.matchAll(/'(\d+)':\['([A-Z]+)','([^']+)'\]/g)) LG[m[1]] = [m[2], m[3]];
} catch (e) { console.log('lg parse err', String(e).slice(0, 60)); }
if (Object.keys(LG).length < 7) LG = FALLBACK;
let cache = {};
try { cache = JSON.parse(fs.readFileSync('arab.json', 'utf8')); } catch {}
const E = cache.events || {};
// Current round per league = max intRound among cached events.
const roundOf = {};
for (const e of Object.values(E)) {
  if (!e || !e.league || e.round === undefined || e.round === '') continue;
  const r = parseInt(e.round, 10);
  if (!r) continue;
  const id = Object.keys(LG).find(k => LG[k][0] === e.league);
  if (!id) continue;
  if (!roundOf[id] || r > roundOf[id]) roundOf[id] = r;
}
let added = 0, updated = 0, rounds = 0;
for (const id of Object.keys(LG)) {
  const round = roundOf[id];
  if (!round) continue; // no cached events yet (new league) — eventsday fills the cache first; rounds complete it from the next run
  const j = await get(`${B}/eventsround.php?id=${id}&r=${round}&s=${SEASON}`);
  await sleep(2500);
  if (!j) continue;
  rounds++;
  for (const e of j.events || []) {
    if (!e.strTimestamp || !e.strHomeTeam) continue;
    const key = e.idEvent;
    const entry = {
      id: 't' + e.idEvent, league: LG[id][0], leagueAr: LG[id][1],
      date: e.strTimestamp.slice(0, 19) + 'Z', status: e.strStatus || '',
      home: e.strHomeTeam, away: e.strAwayTeam,
      homeLogo: e.strHomeTeamBadge || '', awayLogo: e.strAwayTeamBadge || '',
      homeScore: e.intHomeScore ?? '', awayScore: e.intAwayScore ?? '',
      venue: e.strVenue || '', round: e.intRound || '',
    };
    if (E[key]) updated++; else added++;
    E[key] = entry;
  }
}
cache.events = E;
cache.updated = cache.updated || new Date().toISOString();
fs.writeFileSync('arab.json', JSON.stringify(cache));
console.log('rounds ok', rounds, 'leagues, added', added, 'updated', updated, 'events', Object.keys(E).length, 'err', LASTERR);
