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

  /* ---------- forms: sent by email through FormSubmit (endpoint set in build.py, FORM_EMAIL) ---------- */
  $$('form[data-static-form]').forEach(function (f) {
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var s = f.querySelector('.form-status'), btn = f.querySelector('button[type=submit]');
      var say = function (msg, kind) { if (s) { s.textContent = msg; s.dataset.kind = kind || ''; } };
      var endpoint = f.dataset.endpoint;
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

/* ---------- motion layer (middle path) ---------- */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var root = document.documentElement;
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var panel = document.querySelector('.pt-panel');

  try { sessionStorage.removeItem('hga-pt'); } catch (e) {}

  if (reduce) { root.classList.remove('pt-in'); return; }

  /* --- headline words rise out of a mask --- */
  function split(el) {
    var i = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
            var w = document.createElement('span'), wi = document.createElement('span');
            w.className = 'w'; wi.className = 'wi'; wi.style.setProperty('--i', i++); wi.textContent = part;
            w.appendChild(wi); frag.appendChild(w);
          });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1 && n.tagName !== 'BR') { walk(n); }
      });
    })(el);
    el.classList.add('wsplit');
  }
  var heroHeads = $$('.hero h1, .page-hero h1');
  var heads = $$('.band h2, .center-head h2, .sec-head h2');
  heroHeads.concat(heads).forEach(split);
  var heroCopy = $$('.hero-copy');
  heroCopy.forEach(function (c) { c.classList.add('hc'); });

  /* --- photos wipe up into view --- */
  var masks = $$('.pmask');
  masks.forEach(function (m) { m.classList.add('m'); });

  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px' });

  /* the hero plays (and scroll reveals start) as soon as the page or the transition panel clears */
  var played = false;
  function playHero() {
    if (played) return; played = true;
    heroHeads.concat(heroCopy).forEach(function (el) { el.classList.add('in'); });
    heads.concat(masks).forEach(function (el) { io.observe(el); });
  }

  /* --- page transitions --- */
  function reveal() {
    if (!panel) { playHero(); return; }
    if (root.classList.contains('pt-in')) {
      requestAnimationFrame(function () {
        panel.classList.add('out');
        root.classList.remove('pt-in');
        setTimeout(playHero, 260);
        panel.addEventListener('transitionend', function done() {
          panel.removeEventListener('transitionend', done);
          panel.classList.remove('out');
        });
      });
    } else {
      requestAnimationFrame(playHero);
    }
  }
  reveal();

  window.addEventListener('pageshow', function (e) {
    if (e.persisted && panel) { panel.classList.remove('cover', 'out'); root.classList.remove('pt-in'); }
  });

  document.addEventListener('click', function (e) {
    if (!panel || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.target || a.hasAttribute('download')) return;
    var url = new URL(a.href, location.href);
    if (url.origin !== location.origin || !/(\.html|\/)$/.test(url.pathname)) return;
    if (url.pathname === location.pathname && url.search === location.search) return; /* same page / #anchor */
    e.preventDefault();
    try { sessionStorage.setItem('hga-pt', '1'); } catch (err) {}
    panel.classList.add('cover');
    setTimeout(function () { location.href = url.href; }, 560);
  });

  /* --- hero glow leans toward the mouse --- */
  if (fine) {
    $$('.hero, .page-hero').forEach(function (h) {
      var glow = h.querySelector('.hero-glow');
      if (!glow) return;
      h.addEventListener('mousemove', function (e) {
        var r = h.getBoundingClientRect();
        glow.style.setProperty('--mx', ((e.clientX - r.left) / r.width - .5).toFixed(3));
        glow.style.setProperty('--my', ((e.clientY - r.top) / r.height - .5).toFixed(3));
      });
      h.addEventListener('mouseleave', function () { glow.style.setProperty('--mx', 0); glow.style.setProperty('--my', 0); });
    });
  }

  /* --- weighted smooth scrolling (mouse/trackpad on desktop only) --- */
  if (fine) {
    var target = window.scrollY, cur = target, running = false;
    var maxY = function () { return root.scrollHeight - window.innerHeight; };
    var innerScroller = function (el) {
      for (; el && el.nodeType === 1 && el !== document.body && el !== root; el = el.parentElement) {
        var oy = getComputedStyle(el).overflowY;
        if ((oy === 'auto' || oy === 'scroll') && el.scrollHeight > el.clientHeight) return true;
      }
      return false;
    };
    var step = function () {
      cur += (target - cur) * 0.1;
      if (Math.abs(target - cur) < 0.5) { cur = target; running = false; }
      window.scrollTo({ top: cur, behavior: 'instant' });
      if (running) requestAnimationFrame(step);
    };
    window.addEventListener('wheel', function (e) {
      if (e.ctrlKey || e.defaultPrevented || Math.abs(e.deltaX) > Math.abs(e.deltaY) || innerScroller(e.target)) return;
      e.preventDefault();
      var d = e.deltaY * (e.deltaMode === 1 ? 40 : e.deltaMode === 2 ? window.innerHeight : 1);
      if (!running) { target = cur = window.scrollY; }
      target = Math.max(0, Math.min(maxY(), target + d));
      if (!running) { running = true; requestAnimationFrame(step); }
    }, { passive: false });
    /* keyboard, scrollbar or anchor jumps take over from the glide */
    ['keydown', 'mousedown', 'touchstart'].forEach(function (t) {
      window.addEventListener(t, function () { running = false; }, { passive: true });
    });
  }
})();
