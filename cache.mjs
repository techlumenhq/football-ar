// One place every fetcher writes its cache through.
// The rule, stated once so a new feature cannot forget it:
//   an empty or failed fetch must never overwrite good cached data, and a 429 is
//   normal weather - serve what we have, back off, never publish a hole.
// Any fetcher that adds a cache file should use keepGood() before writeCache().
import fs from 'fs';

export const readCache = (path, fallback = {}) => {
  try {
    const v = JSON.parse(fs.readFileSync(path, 'utf8'));
    return v && typeof v === 'object' ? v : fallback;
  } catch { return fallback; }
};

export const isEmpty = v =>
  v === null || v === undefined ||
  (Array.isArray(v) && v.length === 0) ||
  (typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length === 0);

// prev wins when the new value is empty and the old one was not.
export const keepGood = (prev, next) => (isEmpty(next) && !isEmpty(prev) ? prev : next);

export const onBackoff = (state, key, minutes = 30) => {
  const t = state && state.backoff && state.backoff[key];
  return !!t && Date.now() - Date.parse(t) < minutes * 60e3;
};
export const markBackoff = (state, key) => {
  state.backoff = state.backoff || {};
  state.backoff[key] = new Date().toISOString();
};
export const clearBackoff = (state, key) => {
  if (state && state.backoff) delete state.backoff[key];
};

export const writeCache = (path, obj) => fs.writeFileSync(path, JSON.stringify(obj));
