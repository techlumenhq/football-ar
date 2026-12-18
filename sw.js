// Live Koora service worker v37: offline shell + favourite-match notifications
// v37: page navigations are no longer answered with the homepage when the
// network call fails. A reader who opens a story URL got the homepage instead
// of the story, which is worse than the browser's own offline page.
const CACHE = 'lk-v37';
const SHELL = ['/', '/news/', '/live/', '/favorites/', '/manifest.webmanifest', '/img/icon-192.png', '/img/icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  if (u.origin !== location.origin) return; // crests/ads/fonts: browser cache
  // Navigations: let the network answer. No cache-first, and no falling back to
  // '/' — a story URL must never render the homepage.
  if (e.request.mode === 'navigate') return;
  // pages + data: network first, cache fallback (fresh scores, offline shell)
  e.respondWith(
    fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy));
      return r;
    }).catch(() => caches.match(e.request).then(m => m || caches.match('/')))
  );
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/';
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(cs => {
    for (const c of cs) { if ('focus' in c) { c.navigate(url); return c.focus(); } }
    return clients.openWindow(url);
  }));
});
