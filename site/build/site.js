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

  /* ---------- count-up numbers ---------- */
  var counters = $$('[data-count]');
  var runCount = function (el) {
    var to = +el.dataset.count, suf = el.dataset.suffix || '', from = el.hasAttribute('data-plain') ? Math.max(0, to - 60) : 0, t0 = null, dur = 1600;
    if (reduce) { el.textContent = to + suf; return; }
    var step = function (t) {
      if (!t0) t0 = t;
      var k = Math.min(1, (t - t0) / dur), ease = 1 - Math.pow(1 - k, 4);
      el.textContent = Math.round(from + (to - from) * ease) + suf;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };

  /* ---------- reveal on scroll (staggered) ---------- */
  var revealEls = $$('.reveal, .card, .msg-card, .dept, .feature-row, .belief, .leader, .svc, .verses > div, .steps li, .stats-grid > div, .time');
  revealEls.forEach(function (el) {
    el.classList.add('reveal');
    var sibs = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
    el.style.setProperty('--d', Math.min(sibs, 5) * 0.08 + 's');
  });
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { runCount(e.target); io2.unobserve(e.target); } });
    }, { threshold: .6 });
    counters.forEach(function (el) { io2.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in'); });
    counters.forEach(runCount);
  }

  /* ---------- scroll-linked effects ---------- */
  var header = $('.site-header'), prog = $('.progress'), heroBg = $('.hero-bg'), hero = $('.home-hero');
  var fills = $$('[data-fill]'), parallax = $$('.parallax img'), depth = $('[data-depth]');
  var mq = $('[data-marquee] .marquee-track'), mqX = 0, lastY = window.scrollY, vel = 0, dir = 1;
  var vh = window.innerHeight;
  var lights = Array.prototype.slice.call(document.querySelectorAll('.light'));
  window.addEventListener('resize', function () { vh = window.innerHeight; });

  var onScroll = function () {
    var y = window.scrollY, max = document.documentElement.scrollHeight - vh;
    header && header.classList.toggle('scrolled', y > 40);
    if (header && lights.length) {
      var hr = header.querySelector('.header-inner').getBoundingClientRect(), mid = hr.top + hr.height / 2, onL = false;
      lights.forEach(function (sec) { var r = sec.getBoundingClientRect(); if (r.top <= mid && r.bottom >= mid) onL = true; });
      header.classList.toggle('on-light', y > 40 && onL);
    }
    prog && prog.style.setProperty('--sp', max > 0 ? (y / max).toFixed(4) : 0);
    if (reduce) return;
    if (heroBg && y < vh * 1.2) {
      heroBg.style.setProperty('--py', (y * 0.35).toFixed(1) + 'px');
      heroBg.style.setProperty('--hs', (1.08 + y / vh * 0.08).toFixed(3));
    }
    fills.forEach(function (el, i) {
      var r = el.getBoundingClientRect();
      var k = (vh * 0.85 - r.top) / (vh * 0.5) - i * 0.25;
      el.style.setProperty('--p', Math.max(0, Math.min(100, k * 100)).toFixed(1) + '%');
    });
    parallax.forEach(function (img) {
      var r = img.parentElement.getBoundingClientRect();
      var c = (r.top + r.height / 2 - vh / 2) / vh;
      img.style.setProperty('--iy', (c * -60).toFixed(1) + 'px');
    });
    if (depth) {
      var r = depth.getBoundingClientRect(), c = (r.top + r.height / 2 - vh / 2) / vh;
      depth.children[0] && (depth.children[0].style.transform = 'translateY(' + (c * 30).toFixed(1) + 'px)');
      depth.children[1] && (depth.children[1].style.transform = 'translateY(' + (c * -40).toFixed(1) + 'px)');
    }
    vel += (y - lastY) * 0.08; dir = y > lastY ? 1 : y < lastY ? -1 : dir; lastY = y;
  };
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(function () { onScroll(); ticking = false; }); }
  }, { passive: true });
  onScroll();

  // marquee: steady drift, speeds up with scroll, follows scroll direction
  if (mq && !reduce) {
    var half = 0;
    var loop = function () {
      half = half || mq.scrollWidth / 2;
      vel *= 0.92;
      mqX -= (0.6 + Math.abs(vel)) * dir;
      if (mqX <= -half) mqX += half;
      if (mqX > 0) mqX -= half;
      mq.style.transform = 'translate3d(' + mqX.toFixed(2) + 'px,0,0)';
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }

  /* ---------- Instagram rail arrows ---------- */
  $$('[data-rail]').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.closest('section').querySelector('[data-rail-track]');
      if (t) t.scrollBy({ left: +b.dataset.rail * (t.clientWidth * 0.8), behavior: reduce ? 'auto' : 'smooth' });
    });
  });
  // drag to scroll on desktop
  $$('[data-rail-track]').forEach(function (t) {
    var down = false, sx = 0, sl = 0;
    t.addEventListener('mousedown', function (e) { down = true; sx = e.pageX; sl = t.scrollLeft; t.style.scrollSnapType = 'none'; });
    window.addEventListener('mouseup', function () { if (down) { down = false; t.style.scrollSnapType = ''; } });
    t.addEventListener('mousemove', function (e) { if (down) { e.preventDefault(); t.scrollLeft = sl - (e.pageX - sx); } });
  });

  if (reduce) return;

  /* ---------- hero spotlight ---------- */
  if (hero && fine) hero.addEventListener('mousemove', function (e) {
    var r = hero.getBoundingClientRect();
    hero.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    hero.style.setProperty('--my', (e.clientY - r.top) + 'px');
  });
  var light = $('.hero-light');
  if (light && hero) hero.addEventListener('mousemove', function (e) {
    var r = hero.getBoundingClientRect();
    light.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    light.style.setProperty('--my', (e.clientY - r.top) + 'px');
  });

  if (!fine) return;

  /* ---------- 3D tilt + glare on cards ---------- */
  $$('.card, .dept, .msg-card, .svc:not(.feature), .give-card, .vm > div').forEach(function (el) {
    el.setAttribute('data-tilt', '');
    el.addEventListener('mousemove', function (e) {
      var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      el.classList.add('tilting');
      el.style.setProperty('--ry', ((x - .5) * 8).toFixed(2) + 'deg');
      el.style.setProperty('--rx', ((.5 - y) * 8).toFixed(2) + 'deg');
      el.style.setProperty('--gx', (x * 100) + '%');
      el.style.setProperty('--gy', (y * 100) + '%');
    });
    el.addEventListener('mouseleave', function () {
      el.classList.remove('tilting');
      el.style.setProperty('--rx', '0deg'); el.style.setProperty('--ry', '0deg');
    });
  });

  /* ---------- magnetic buttons ---------- */
  $$('.btn, .socials a').forEach(function (b) {
    b.classList.add('mag');
    b.addEventListener('mousemove', function (e) {
      var r = b.getBoundingClientRect();
      var x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
      b.style.transform = 'translate(' + (x * 0.25).toFixed(1) + 'px,' + (y * 0.35).toFixed(1) + 'px)';
    });
    b.addEventListener('mouseleave', function () { b.style.transform = ''; });
  });

  /* ---------- custom cursor ---------- */
  var cur = $('.cursor'), dot = $('.cursor-dot');
  if (cur && dot) {
    var mx = -100, my = -100, cx = -100, cy = -100;
    document.addEventListener('mousemove', function (e) {
      mx = e.clientX; my = e.clientY;
      dot.style.transform = 'translate3d(' + mx + 'px,' + my + 'px,0)';
      document.body.classList.add('has-cursor');
    });
    document.addEventListener('mouseleave', function () { document.body.classList.remove('has-cursor'); });
    (function follow() {
      cx += (mx - cx) * 0.18; cy += (my - cy) * 0.18;
      cur.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)';
      requestAnimationFrame(follow);
    })();
    var label = function (el) {
      if (el.closest('.msg-card')) return 'Read';
      if (el.closest('.gallery a')) return 'View';
      if (el.closest('a.card')) return 'Open';
      return '';
    };
    document.addEventListener('mouseover', function (e) {
      var t = e.target;
      if (t.closest('a, button, summary, label')) {
        cur.classList.add('hover'); cur.classList.remove('text');
        var l = label(t); l ? cur.setAttribute('data-label', l) : cur.removeAttribute('data-label');
      } else if (t.closest('input, textarea')) {
        cur.classList.add('text'); cur.classList.remove('hover'); cur.removeAttribute('data-label');
      } else {
        cur.classList.remove('hover', 'text'); cur.removeAttribute('data-label');
      }
    });
  }

  /* ---------- page transitions ---------- */
  $$('a[href]').forEach(function (a) {
    var h = a.getAttribute('href');
    if (!h || h.charAt(0) === '#' || a.target === '_blank' || /^(https?:|mailto:|tel:)/.test(h)) return;
    a.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      document.body.classList.add('leaving');
      setTimeout(function () { location.href = a.href; }, 320);
    });
  });
  window.addEventListener('pageshow', function (e) { if (e.persisted) document.body.classList.remove('leaving'); });
})();
