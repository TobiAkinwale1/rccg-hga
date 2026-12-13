(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var root = document.documentElement;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------- nav ---------- */
  var btn = $('.menu-btn'), nav = $('#nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', open);
  });
  $$('.sub-toggle').forEach(function (t) {
    t.addEventListener('click', function (ev) {
      ev.stopPropagation();
      var li = t.parentElement, open = !li.classList.contains('open');
      $$('.has-sub.open').forEach(function (o) { o.classList.remove('open'); o.firstElementChild.setAttribute('aria-expanded', 'false'); });
      if (open) { li.classList.add('open'); t.setAttribute('aria-expanded', 'true'); }
    });
  });
  document.addEventListener('click', function () { $$('.has-sub.open').forEach(function (o) { o.classList.remove('open'); }); });

  /* ---------- forms: emailed through FormSubmit. The address lives in assets/forms.js, not in the page. ---------- */
  function formEndpoint() {
    var cfg = window.HGA_FORMS || {};
    var alias = String(cfg.alias || '').trim().replace(/^https?:\/\/formsubmit\.co\/(?:ajax\/)?/i, '').replace(/\/+$/, '');
    var email = String(cfg.email || '').trim();
    if (alias && alias.indexOf('@') === -1 && alias.indexOf(' ') === -1) return 'https://formsubmit.co/ajax/' + alias;
    if (email.indexOf('@') !== -1 && email.indexOf(' ') === -1) return 'https://formsubmit.co/ajax/' + email;
    return '';
  }
  $$('form[data-static-form]').forEach(function (f) {
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var s = f.querySelector('.form-status'), btn = f.querySelector('button[type=submit]');
      var say = function (msg, kind) { if (s) { s.textContent = msg; s.dataset.kind = kind || ''; } };
      var endpoint = formEndpoint();
      if (!endpoint) { say('This form isn\'t connected yet. Please call the church office at 410-944-3323.', 'error'); return; }
      var data = {};
      new FormData(f).forEach(function (v, k) { data[k] = v; });
      if (data._honey) return;                        /* spam bot filled the hidden field */
      btn && (btn.disabled = true);
      say('Sending…');
      fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || String(j.success) === 'false') throw new Error(j.message || 'failed'); }); })
        .then(function () { say(f.dataset.thanks || 'Thank you — we received your message.', 'ok'); f.reset(); })
        .catch(function () { say('Sorry, that didn\'t send. Please try again, or call the church office at 410-944-3323.', 'error'); })
        .then(function () { btn && (btn.disabled = false); });
    });
  });

  /* ---------- hero intro ---------- */
  requestAnimationFrame(function () { requestAnimationFrame(function () { document.body.classList.add('loaded'); }); });

  /* ---------- next service countdown (Baltimore time) ---------- */
  var cd = $('[data-countdown]');
  if (cd) {
    // [weekday 0=Sun, start hour, start min, length in minutes, label]
    var SVC = [[0, 8, 30, 105, 'Sunday · 8:30 AM'], [0, 10, 30, 120, 'Sunday · 10:30 AM'], [3, 19, 0, 90, 'Wednesday · 7:00 PM Bible Study']];
    var lbl = $('[data-cd-label]', cd), tm = $('[data-cd-time]', cd), left = $('[data-cd-left]', cd);
    var nyNow = function () { return new Date(new Date().toLocaleString('en-US', { timeZone: 'America/New_York' })); };
    var tick = function () {
      var now = nyNow(), best = null;
      for (var add = 0; add < 8 && !best; add++) {
        SVC.forEach(function (s) {
          var d = new Date(now); d.setDate(now.getDate() + add);
          if (d.getDay() !== s[0]) return;
          d.setHours(s[1], s[2], 0, 0);
          var end = new Date(d.getTime() + s[3] * 60000);
          if (end > now && (!best || d < best.start)) best = { start: d, end: end, label: s[4] };
        });
      }
      if (!best) return;
      tm.textContent = best.label;
      if (best.start <= now) {
        cd.classList.add('is-live'); lbl.textContent = 'Live now'; left.textContent = '';
      } else {
        cd.classList.remove('is-live'); lbl.textContent = 'Next service';
        var ms = best.start - now, dd = Math.floor(ms / 864e5), hh = Math.floor(ms / 36e5) % 24, mm = Math.floor(ms / 6e4) % 60, ss = Math.floor(ms / 1e3) % 60;
        var p = function (n) { return (n < 10 ? '0' : '') + n; };
        left.textContent = 'in ' + (dd ? dd + 'd ' : '') + p(hh) + 'h ' + p(mm) + 'm ' + p(ss) + 's';
      }
    };
    tick(); setInterval(tick, 1000);
  }

  /* ---------- header shadow once the page scrolls ---------- */
  var header = $('.site-header');
  var onScroll = function () { header && header.classList.toggle('scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---------- gentle fade-in as sections enter ---------- */
  var revealEls = $$('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in'); });
  }
})();
