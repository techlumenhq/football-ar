// Live Koora PWA: install prompt + favourite-team kickoff/goal notifications.
// Notifications fire while the site/app is open (incl. background tab);
// true push would need a server, which this static site does not have.
(function () {
  var deferred = null;
  var bar = document.createElement('div');
  bar.id = 'lk-pwa-bar';
  bar.style.cssText = 'position:fixed;bottom:84px;inset-inline-start:14px;z-index:60;display:flex;gap:8px;flex-direction:column';
  document.body.appendChild(bar);
  function chip(label) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = label;
    b.style.cssText = 'background:#101114;color:#fff;border:1px solid #555;border:0;border-radius:999px;padding:10px 16px;font:700 14px Cairo,sans-serif;box-shadow:0 4px 16px rgba(0,0,0,.25);cursor:pointer';
    bar.appendChild(b); return b;
  }
  // --- install ---
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault(); deferred = e;
    if (localStorage.getItem('lk-install-dismissed')) return;
    var b = chip('📲 ثبّت تطبيق لايف كورة');
    b.onclick = function () {
      deferred.prompt();
      deferred.userChoice.then(function (r) {
        if (r.outcome !== 'accepted') localStorage.setItem('lk-install-dismissed', '1');
        b.remove(); deferred = null;
      });
    };
  });
  // --- notifications ---
  if (!('Notification' in window)) return;
  var on = localStorage.getItem('lk-notify') === '1' && Notification.permission === 'granted';
  var nb = chip(on ? '🔔 إشعارات المفضلة مفعّلة' : '🔔 فعّل إشعارات فريقك المفضل');
  nb.onclick = function () {
    if (on) { on = false; localStorage.setItem('lk-notify', '0'); nb.textContent = '🔔 فعّل إشعارات فريقك المفضل'; return; }
    Notification.requestPermission().then(function (p) {
      if (p === 'granted') { on = true; localStorage.setItem('lk-notify', '1'); nb.textContent = '🔔 إشعارات المفضلة مفعّلة'; notify('لايف كورة', 'غادي نعلموك ببداية مباريات فرقك المفضلة والأهداف ⚽', '/'); }
    });
  };
  function notify(title, body, url) {
    if (navigator.serviceWorker && navigator.serviceWorker.ready) {
      navigator.serviceWorker.ready.then(function (r) {
        r.showNotification(title, { body: body, icon: '/img/icon-192.png', badge: '/img/icon-192.png', dir: 'rtl', lang: 'ar', data: { url: url } });
      }).catch(function () { try { new Notification(title, { body: body }); } catch (e) {} });
    }
  }
  var prev = {};
  function poll() {
    if (!on) return;
    var fav = [];
    try { fav = JSON.parse(localStorage.getItem('lk-fav') || '[]'); } catch (e) {}
    if (!fav.length) return;
    fetch('/data.json?v=' + Date.now()).then(function (r) { return r.json(); }).then(function (d) {
      (d.matches || []).forEach(function (m) {
        if (fav.indexOf(m.home) < 0 && fav.indexOf(m.away) < 0) return;
        var p = prev[m.id], score = (m.homeScore || 0) + '-' + (m.awayScore || 0);
        if (p) {
          if (p.state !== 'in' && m.state === 'in')
            notify('⚽ بدأت المباراة', m.homeAr + ' × ' + m.awayAr + ' — ' + (m.leagueAr || ''), '/match/' + m.id + '/');
          else if (m.state === 'in' && p.score !== score)
            notify('🥅 هدف! ' + m.homeAr + ' ' + score + ' ' + m.awayAr, m.leagueAr || '', '/match/' + m.id + '/');
          else if (p.state === 'in' && m.state === 'post')
            notify('🏁 نهاية المباراة', m.homeAr + ' ' + score + ' ' + m.awayAr, '/match/' + m.id + '/');
        }
        prev[m.id] = { state: m.state, score: score };
      });
    }).catch(function () {});
  }
  poll(); setInterval(poll, 60000);
})();
