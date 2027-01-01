// Live Koora PWA: install prompt + favourite-team kickoff/goal notifications.
// Notifications fire while the site/app is open (incl. background tab);
// true push would need a server, which this static site does not have.
(function () {
  // New design: pages generated before 2027-01 still inline the old theme CSS.
  // Load the shared stylesheet once, and keep the dark look as the default.
  // Dark only. A phone that still holds the value the old toggle wrote was
  // rendering the home page light while the generated pages stayed dark, so
  // pin the theme here as well as in lk.css and drop the stale key.
  try {
    document.documentElement.setAttribute('data-theme', 'dark');
    localStorage.removeItem('lk-theme');
  } catch (e) {}
  // Old templates carry the inline style#onedark block that forces a flat
  // #eeeeee background; the new ones do not. Mark them before the stylesheet
  // loads so lk.css can restyle that markup on the new palette.
  if (document.getElementById('onedark')) document.documentElement.setAttribute('data-lk-legacy', '1');
  if (!document.querySelector('link[href*="lk.css"]')) {
    var css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = '/assets/lk.css?v=4';
    document.head.appendChild(css);
  }

  // Scrolling nav: mark which side still has items, so the stylesheet can fade
  // that edge instead of leaving a letter cut in half.
  (function () {
    var nav = document.querySelector('.top nav');
    if (!nav) return;
    function upd() {
      var max = nav.scrollWidth - nav.clientWidth;
      var pos = Math.abs(nav.scrollLeft);
      var rtl = getComputedStyle(nav).direction === 'rtl';
      var atStart = pos <= 2, atEnd = pos >= max - 2;
      nav.classList.toggle('nav-more-start', !atStart);
      nav.classList.toggle('nav-more-end', !atEnd);
      if (!rtl && max <= 0) { nav.classList.remove('nav-more-start'); nav.classList.remove('nav-more-end'); }
    }
    nav.addEventListener('scroll', upd, { passive: true });
    window.addEventListener('resize', upd);
    upd();
    setTimeout(upd, 400);
  })();
  var deferred = null;
  // The chips live in the flow, never floating. As a fixed pill the row sat on
  // top of the copy on every page (the consent banner pushed it further up, into
  // the middle of a paragraph), so it goes at the top of the page's main column
  // where it can push content down instead of covering it.
  var bar = document.createElement('div');
  bar.id = 'lk-pwa-bar';
  bar.style.cssText = 'display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:12px 0 2px';
  var host = document.querySelector('main') || document.body;
  if (host === document.body) document.body.appendChild(bar);
  else host.parentNode.insertBefore(bar, host);
  // The header nav is a single scrollable row on narrow screens: keep the
  // current page's item in view instead of leaving it clipped at the edge.
  try {
    var nv = document.querySelector('.top nav');
    var on = nv && nv.querySelector('a.on, a.active');
    if (nv && on && on.scrollIntoView) on.scrollIntoView({inline: 'center', block: 'nearest'});
  } catch (e) {}

  function chip(label) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = label;
    b.style.cssText = 'background:#eeeeee;color:#000000;border:1px solid #aaaaaa;border:0;border-radius:999px;padding:10px 16px;font:700 14px Cairo,sans-serif;box-shadow:0 4px 16px rgba(255,255,255,.25);cursor:pointer';
    bar.appendChild(b); return b;
  }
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
