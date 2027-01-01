// Live Koora PWA: install prompt + favourite-team kickoff/goal notifications.
// Notifications fire while the site/app is open (incl. background tab);
// true push would need a server, which this static site does not have.
(function () {
  // New design: pages generated before 2027-01 still inline the old theme CSS.
  // Load the shared stylesheet once, and keep the dark look as the default.
  try {
    if (!localStorage.getItem('lk-theme')) document.documentElement.setAttribute('data-theme', 'dark');
  } catch (e) {}
  // Old templates carry the inline style#onedark block that forces a flat
  // #101114 background; the new ones do not. Mark them before the stylesheet
  // loads so lk.css can restyle that markup on the new palette.
  if (document.getElementById('onedark')) document.documentElement.setAttribute('data-lk-legacy', '1');
  if (!document.querySelector('link[href*="lk.css"]')) {
    var css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = '/assets/lk.css?v=2';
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
  var bar = document.createElement('div');
  bar.id = 'lk-pwa-bar';
  bar.style.cssText = 'position:fixed;bottom:84px;inset-inline-start:14px;z-index:60;display:flex;gap:8px;flex-direction:column';
  document.body.appendChild(bar);
  // Old templates have no bottom tab bar, so a fixed chip covers whatever is
  // under it. Put the chips in the flow instead, after the page content.
  if (document.documentElement.getAttribute('data-lk-legacy')) {
    var host = document.querySelector('main') || document.body;
    bar.style.position = 'static';
    bar.style.margin = '16px 14px 0';
    bar.style.flexDirection = 'row';
    bar.style.flexWrap = 'wrap';
    bar.style.insetInlineStart = 'auto';
    host.appendChild(bar);
  }
  // The header nav is a single scrollable row on narrow screens: keep the
  // current page's item in view instead of leaving it clipped at the edge.
  try {
    var nv = document.querySelector('.top nav');
    var on = nv && nv.querySelector('a.on, a.active');
    if (nv && on && on.scrollIntoView) on.scrollIntoView({inline: 'center', block: 'nearest'});
  } catch (e) {}

  // Keep the chips clear of the consent banner. The banner (#lk-consent) is
  // position:fixed bottom:0 and is about 120px tall on a 390px viewport, so a
  // fixed bottom:84px put the chips on top of its text and its two buttons.
  function placeBar() {
    var c = document.getElementById('lk-consent');
    var visible = !!(c && c.style.display !== 'none' && c.getBoundingClientRect().height > 0);
    if (visible) { bar.style.display = 'none'; return; }
    bar.style.display = 'flex';
    bar.style.bottom = '84px';
  }
  var c0 = document.getElementById('lk-consent');
  if (c0 && window.ResizeObserver) new ResizeObserver(placeBar).observe(c0);
  if (c0 && window.MutationObserver) new MutationObserver(placeBar).observe(c0, { attributes: true, attributeFilter: ['style', 'class'] });
  if (window.MutationObserver) new MutationObserver(placeBar).observe(bar, { childList: true });
  var ticks = 0;
  var iv = setInterval(function () { placeBar(); if (++ticks > 40) clearInterval(iv); }, 500);
  window.addEventListener('scroll', placeBar, { passive: true });
  window.addEventListener('load', placeBar);
  function chip(label) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = label;
    b.style.cssText = 'background:#101114;color:#fff;border:1px solid #555;border:0;border-radius:999px;padding:10px 16px;font:700 14px Cairo,sans-serif;box-shadow:0 4px 16px rgba(0,0,0,.25);cursor:pointer';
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
