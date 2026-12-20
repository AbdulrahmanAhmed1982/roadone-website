/* Road One — progressive enhancements. The site works without JavaScript. */
(function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.add('js');
  var RO = window.RO || {};
  var mqReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  function reduceMotion() { return mqReduce.matches || doc.classList.contains('a11y-motion'); }
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } }

  // ---------------------------------------------------------------- language memory
  store('ro-lang', RO.lang || 'ar');
  $$('[data-lang-switch]').forEach(function (a) {
    a.addEventListener('click', function () { store('ro-lang', a.getAttribute('data-lang-switch')); });
  });

  // ---------------------------------------------------------------- header
  var header = $('[data-header]');
  function setHdrH() { if (header) doc.style.setProperty('--hdr-h', header.getBoundingClientRect().height + 'px'); }
  var toTop = $('[data-to-top]');
  if (header) {
    var ticking = false;
    var onScroll = function () {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () {
        var y = window.scrollY;
        header.classList.toggle('is-scrolled', y > 24);
        if (toTop) toTop.hidden = y < 700;
        ticking = false; setHdrH();
      });
    };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', setHdrH);
    header.addEventListener('transitionend', setHdrH);
  }
  if (toTop) toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduceMotion() ? 'auto' : 'smooth' }); var m = $('#main'); if (m) m.focus({ preventScroll: true }); });

  // Current nav item
  var nav = $('[data-nav]');
  // Fit the header menu: some languages have longer labels. Try a tighter menu, then fall back to the menu button.
  var hdrInner = $('.header-inner');
  function desktopNav() { return window.innerWidth > 1280 && !doc.classList.contains('nav-collapse'); }
  function fitNav() {
    if (!hdrInner) return;
    doc.classList.remove('nav-tight', 'nav-collapse');
    if (window.innerWidth <= 1280) return;
    var out = function (b, r) { return b.width > 0 && (b.left < r.left - 1 || b.right > r.right + 1); };
    var over = function () {
      var r = { left: 0, right: doc.clientWidth }, bad = false;  // the header may run past its container, not past the window
      Array.prototype.forEach.call(hdrInner.children, function (c) { if (out(c.getBoundingClientRect(), r)) bad = true; });
      if (nav) { var nr = nav.getBoundingClientRect(); $$('.nav-list > li', nav).forEach(function (li) { if (out(li.getBoundingClientRect(), nr)) bad = true; }); }
      return bad;
    };
    if (over()) { doc.classList.add('nav-tight'); if (over()) doc.classList.add('nav-collapse'); }
  }
  fitNav();
  var fitT; window.addEventListener('resize', function () { clearTimeout(fitT); fitT = setTimeout(fitNav, 120); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitNav);
  if (nav) {
    var cur = nav.getAttribute('data-current');
    if (cur) { var li = nav.querySelector('[data-nav-key="' + cur + '"]'); if (li) { li.classList.add('is-current'); var a = li.querySelector('a'); if (a) a.setAttribute('aria-current', 'page'); } }
  }

  // Dropdowns (mega menus)
  $$('.has-dd').forEach(function (li) {
    var btn = li.querySelector('.dd-btn');
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = !li.classList.contains('is-open');
      $$('.has-dd.is-open').forEach(function (o) { if (o !== li) { o.classList.remove('is-open'); o.querySelector('.dd-btn').setAttribute('aria-expanded', 'false'); } });
      li.classList.toggle('is-open', open); btn.setAttribute('aria-expanded', String(open));
    });
    li.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && li.classList.contains('is-open')) { li.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
    });
    li.addEventListener('focusout', function (e) {
      if (desktopNav() && !li.contains(e.relatedTarget)) { li.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); }
    });
  });

  // Mobile menu
  var toggle = $('[data-menu-toggle]');
  if (toggle && nav) {
    var setOpen = function (open) {
      setHdrH();
      toggle.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
      doc.classList.toggle('menu-is-open', open);
      document.body.style.overflow = open ? 'hidden' : '';
    };
    toggle.addEventListener('click', function () { setOpen(toggle.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { setOpen(false); toggle.focus(); } });
    nav.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a && !a.classList.contains('dd-link')) setOpen(false); else if (a) setOpen(false); });
    window.addEventListener('resize', function () { if (desktopNav()) setOpen(false); });
  }

  // Popover panels (accessibility, colours, language)
  var pops = $$('[data-pop]');
  function closePops(except) {
    pops.forEach(function (b) { if (b === except) return; b.setAttribute('aria-expanded', 'false'); var p = document.getElementById(b.getAttribute('aria-controls')); if (p) p.hidden = true; });
  }
  pops.forEach(function (b) {
    var panel = document.getElementById(b.getAttribute('aria-controls'));
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = b.getAttribute('aria-expanded') !== 'true';
      closePops(b); b.setAttribute('aria-expanded', String(open)); panel.hidden = !open;
      if (open) { setHdrH(); var f = panel.querySelector('button, a, input'); if (f && e.detail === 0) f.focus(); }
    });
    panel.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closePops(); b.focus(); } });
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.pop')) closePops();
    if (!e.target.closest('.has-dd')) $$('.has-dd.is-open').forEach(function (o) { o.classList.remove('is-open'); o.querySelector('.dd-btn').setAttribute('aria-expanded', 'false'); });
  });

  // ---------------------------------------------------------------- themes
  var swatches = $$('[data-theme-set]');
  function applyTheme(t) {
    if (!t || t === 'classic') { doc.removeAttribute('data-theme'); store('ro-theme', null); t = 'classic'; }
    else { doc.setAttribute('data-theme', t); store('ro-theme', t); }
    swatches.forEach(function (s) { s.setAttribute('aria-pressed', String(s.getAttribute('data-theme-set') === t)); });
    var meta = $('meta[name="theme-color"]'); if (meta) meta.content = t === 'midnight' ? '#081733' : (t === 'royal' ? '#0B2E6B' : '#102C54');
  }
  applyTheme(store('ro-theme') || 'classic');
  swatches.forEach(function (s) { s.addEventListener('click', function () { applyTheme(s.getAttribute('data-theme-set')); }); });
  var tr = $('[data-theme-reset]'); if (tr) tr.addEventListener('click', function () { applyTheme('classic'); });

  // ---------------------------------------------------------------- accessibility
  var A;
  try { A = JSON.parse(store('ro-a11y') || '{}'); } catch (e) { A = {}; }
  var fontOut = $('[data-a11y-font-out]');
  function saveA() { store('ro-a11y', JSON.stringify(A)); }
  function applyA() {
    var scale = A.font || 1;
    if (scale === 1) doc.style.removeProperty('--a11y-scale'); else doc.style.setProperty('--a11y-scale', scale);
    if (fontOut) fontOut.textContent = Math.round(scale * 100) + '%';
    ['contrast', 'lowvision', 'motion', 'links', 'spacing'].forEach(function (k) {
      doc.classList.toggle('a11y-' + k, !!A[k]);
      var b = $('[data-a11y="' + k + '"]'); if (b) b.setAttribute('aria-pressed', String(!!A[k]));
    });
    setHdrH();
  }
  applyA();
  $$('[data-a11y-font]').forEach(function (b) {
    b.addEventListener('click', function () {
      var s = Math.round(((A.font || 1) + Number(b.getAttribute('data-a11y-font')) * 0.1) * 10) / 10;
      A.font = Math.min(1.5, Math.max(0.9, s)); saveA(); applyA();
    });
  });
  $$('[data-a11y]').forEach(function (b) {
    b.addEventListener('click', function () { var k = b.getAttribute('data-a11y'); A[k] = !A[k]; saveA(); applyA(); if (k === 'motion') startTicker(); });
  });
  var ar = $('[data-a11y-reset]'); if (ar) ar.addEventListener('click', function () { A = {}; store('ro-a11y', null); applyA(); startTicker(); });

  // ---------------------------------------------------------------- news ticker
  var ticker = $('[data-ticker]');
  var track = ticker && $('[data-ticker-track]', ticker);
  var tBtn = ticker && $('[data-ticker-toggle]', ticker);
  var cloned = false;
  function startTicker() {
    if (!track) return;
    // The ticker keeps moving under the OS reduced-motion setting (slower, pausable); the site's own
    // accessibility switch "Reduce motion" stops it completely.
    if (doc.classList.contains('a11y-motion')) { track.classList.remove('is-running'); return; }
    if (!cloned) {
      $$('li', track).forEach(function (li) { var c = li.cloneNode(true); c.setAttribute('aria-hidden', 'true'); $$('a', c).forEach(function (a) { a.tabIndex = -1; }); track.appendChild(c); });
      cloned = true;
    }
    var w = track.scrollWidth / 2;
    track.style.setProperty('--tk-dur', Math.max(30, Math.round(w / 55)) + 's');
    track.classList.add('is-running');
  }
  if (tBtn) tBtn.addEventListener('click', function () {
    var paused = ticker.classList.toggle('is-paused');
    tBtn.setAttribute('aria-pressed', String(paused));
    var sr = tBtn.querySelector('.sr-only'); if (sr) sr.textContent = tBtn.getAttribute(paused ? 'data-l-play' : 'data-l-pause');
  });
  // Merge items refreshed from official feeds (assets/data/news-auto.json, written by a scheduled workflow).
  function mergeAutoNews() {
    if (!track || (RO.lang !== 'ar' && RO.lang !== 'en') || !window.fetch) return startTicker();
    fetch(RO.root + 'assets/data/news-auto.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      var items = d && d.items ? d.items.filter(function (x) { return x.lang === RO.lang; }) : [];
      var have = {}; $$('a', track).forEach(function (a) { have[a.href] = 1; });
      var firstDate = ($('time', track) || {}).getAttribute ? $('time', track).getAttribute('datetime') : '';
      items.slice(0, 6).reverse().forEach(function (x) {
        if (have[x.url] || !/^https:\/\/(www\.)?(mof|tax)\.gov\.ae\//.test(x.url) || x.date < firstDate) return;
        var li = document.createElement('li'); var a = document.createElement('a');
        a.href = x.url; a.rel = 'noopener'; a.target = '_blank';
        var t = document.createElement('time'); t.dateTime = x.date; t.textContent = x.date_txt || x.date;
        var s = document.createElement('span'); s.className = 'tk-src'; s.textContent = x.source;
        var h = document.createElement('span'); h.className = 'tk-t'; h.textContent = x.title;
        a.appendChild(t); a.appendChild(s); a.appendChild(h); li.appendChild(a); track.insertBefore(li, track.firstChild);
      });
    }).catch(function () {}).then(startTicker);
  }
  // Start right away (the script is deferred): waiting for every image to load left the ticker still for seconds.
  if (track) mergeAutoNews();

  // ---------------------------------------------------------------- reveal on scroll + counters + timeline
  var reveals = $$('.reveal');
  $$('.svc-cards, .ft-grid, .tax-cards, .values, .why-cards, .phases, .benefits, .pk-plans, .pk-cards, .pk-subs').forEach(function (g) {
    $$('.reveal', g).forEach(function (el, i) { el.style.setProperty('--d', Math.min(i, 6) * 90 + 'ms'); });
  });
  // Table rows and feature ticks settle in sequence (CSS reads --r / --k).
  $$('.pm-table, .pk-table').forEach(function (t) { $$('tbody tr', t).forEach(function (tr, i) { tr.style.setProperty('--r', Math.min(i, 16)); }); });
  $$('.pk-incl').forEach(function (ul) { $$('li', ul).forEach(function (li, i) { li.style.setProperty('--k', i); }); });
  // Prices count up to their value once, when the card comes into view. The final figure is the page's own text,
  // and screen readers only ever get the final figure.
  function countMoney(scope) {
    if (reduceMotion()) return;
    $$('.money-n[data-n]', scope).forEach(function (el) {
      var target = parseInt(el.getAttribute('data-n'), 10); if (!target || el._counted) return; el._counted = true;
      var final = el.textContent; var t0 = null; var dur = 900;
      el.setAttribute('aria-hidden', 'true');
      var live = document.createElement('span'); live.className = 'sr-only'; live.textContent = final; el.parentNode.appendChild(live);
      function step(ts) { if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / dur); var e = 1 - Math.pow(1 - p, 4);
        el.textContent = p < 1 ? Math.round(target * e).toLocaleString('en-US') : final; if (p < 1) requestAnimationFrame(step); }
      requestAnimationFrame(step);
    });
  }
  function countUp(el) {
    var raw = el.textContent.trim(); var m = raw.match(/^([\d,]+)(.*)$/); if (!m) return;
    var target = parseInt(m[1].replace(/,/g, ''), 10); if (!target || target < 10) return;
    var start = target > 1900 && target < 2100 ? target - 30 : 0; var t0 = null; var dur = 1400;
    var fmt = function (n) { return target > 1900 && target < 2100 ? String(n) : n.toLocaleString('en-US'); };
    function step(ts) { if (!t0) t0 = ts; var p = Math.min(1, (ts - t0) / dur); var e = 1 - Math.pow(1 - p, 3); el.textContent = fmt(Math.round(start + (target - start) * e)) + m[2]; if (p < 1) requestAnimationFrame(step); }
    requestAnimationFrame(step);
  }
  var timelines = $$('[data-timeline]');
  if (!reduceMotion() && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target; el.classList.add('is-in'); io.unobserve(el);
        if (el.classList.contains('glance')) $$('.fig-n', el).forEach(countUp);
        if (el.classList.contains('pk-plan') || el.classList.contains('pk-card')) countMoney(el);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    reveals.forEach(function (el) { io.observe(el); });
    timelines.forEach(function (el) { io.observe(el); });
    $$('.glance').forEach(function (el) { io.observe(el); });
  } else {
    reveals.concat(timelines).forEach(function (el) { el.classList.add('is-in'); });
  }

  // Timeline tabs
  timelines.forEach(function (tl) {
    var tabs = $$('[role="tab"]', tl); var panels = $$('[data-tl-panel]', tl);
    function select(i, focus) {
      tabs.forEach(function (t, j) { var on = i === j; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; panels[j].classList.toggle('is-active', on); });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (e) {
        var rtl = doc.dir === 'rtl'; var n = tabs.length; var k = e.key;
        if (k === 'ArrowRight' || k === 'ArrowLeft') { e.preventDefault(); var d = (k === 'ArrowRight') !== rtl ? 1 : -1; select((i + d + n) % n, true); }
        if (k === 'Home') { e.preventDefault(); select(0, true); } if (k === 'End') { e.preventDefault(); select(n - 1, true); }
      });
    });
    var initial = tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; });
    select(initial < 0 ? 0 : initial);
  });

  // ---------------------------------------------------------------- key dates (days remaining, hide past)
  var today = new Date(); today.setHours(0, 0, 0, 0);
  var I = RO.i18n || {};
  function daysTo(iso) { var p = iso.split('-'); var d = new Date(+p[0], +p[1] - 1, +p[2]); return Math.round((d - today) / 864e5); }
  function countUp(el, n) {
    // the "in N days" figure counts up once the card is on screen (motion only)
    var done = false;
    function run() {
      if (done) return; done = true; var t0 = null, dur = 1100;
      (function step(ts) { if (!t0) t0 = ts; var k = Math.min(1, (ts - t0) / dur); var v = Math.round(n * (1 - Math.pow(1 - k, 3)));
        el.textContent = I.days.replace('{n}', v); if (k < 1) requestAnimationFrame(step); })(performance.now());
    }
    if ('IntersectionObserver' in window) {
      var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); setTimeout(run, 350); } }, { threshold: .4 }); o.observe(el);
    } else run();
  }
  $$('[data-kd-list]').forEach(function (list) {
    var limit = +list.getAttribute('data-kd-limit') || 0; var shown = 0;
    $$('[data-kd-date]', list).forEach(function (li) {
      var n = daysTo(li.getAttribute('data-kd-date'));
      var past = n < 0; li.hidden = past || (limit && shown >= limit); if (!li.hidden) shown++;
      var left = $('[data-kd-left]', li); if (left && !past && I.days) left.textContent = n === 0 ? I.today : I.days.replace('{n}', n);
      if (!li.hidden) {
        // progress toward the deadline over the last 12 months, drawn by .kd-bar; first visible card is the next deadline
        li.style.setProperty('--kd-p', Math.max(.04, Math.min(1, 1 - n / 365)).toFixed(3));
        li.style.setProperty('--i', shown - 1);
        if (shown === 1) li.classList.add('is-next');
        if (left && n > 1 && I.days && !doc.classList.contains('a11y-motion')) countUp(left, n);
      }
    });
    var none = list.parentNode.querySelector('[data-kd-none]'); if (none) none.hidden = shown > 0;
    // play the entrance when the list scrolls into view (cards, bars, icon); off under the site's "Reduce motion" switch
    if (!doc.classList.contains('a11y-motion')) {
      var cards = $$('.kd-card:not([hidden])', list);
      var wrap = list.closest('.hero-card');
      var go = function () { cards.forEach(function (c) { c.classList.add('kd-anim'); }); if (wrap) wrap.classList.add('kd-anim-wrap'); };
      if ('IntersectionObserver' in window) {
        var lo = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { lo.disconnect(); go(); } }, { threshold: .1 });
        lo.observe(list);
      } else go();
    }
  });
  // Home hero: deadlines rotate one at a time with a spinning ring and a live countdown (owner request, Dec 2026).
  // Plays for every visitor like the ticker; the site's own "Reduce motion" switch shows the plain list of three instead.
  $$('[data-kd-rotator]').forEach(function (box) {
    var list = $('[data-kd-list]', box); if (!list) return;
    var cards = $$('.kd-card:not([hidden])', list);
    if (doc.classList.contains('a11y-motion') || !cards.length) { cards.forEach(function (c, i) { if (i >= 3) c.hidden = true; }); return; }
    var units = (box.getAttribute('data-kd-units') || 'd|h|m|s').split('|');
    box.classList.add('kd-rot');
    var cur = 0, timer = null, userPaused = false, hover = false, DUR = 5500;
    cards.forEach(function (c, i) {
      var iso = c.getAttribute('data-kd-date').split('-');
      // deadline = end of that day, UAE time (UTC+4)
      c._end = Date.UTC(+iso[0], +iso[1] - 1, +iso[2], 23 - 4, 59, 59);
      var clk = document.createElement('div'); clk.className = 'kd-clock'; clk.setAttribute('aria-hidden', 'true');
      clk.innerHTML = units.map(function (u) { return '<span><b>0</b><small>' + u + '</small></span>'; }).join('');
      var host = $('.kd-bar', c); host.parentNode.insertBefore(clk, host);
      c._clk = $$('b', clk);
      c.setAttribute('aria-roledescription', 'slide');
      c.setAttribute('aria-label', (box.getAttribute('data-kd-of') || '{i}/{n}').replace('{i}', i + 1).replace('{n}', cards.length));
    });
    function pad(n) { return n < 10 ? '0' + n : '' + n; }
    function tick() {
      var c = cards[cur], s = Math.max(0, Math.floor((c._end - Date.now()) / 1000));
      var v = [Math.floor(s / 86400), Math.floor(s % 86400 / 3600), Math.floor(s % 3600 / 60), s % 60];
      c._clk.forEach(function (b, i) { var t = i ? pad(v[i]) : '' + v[i]; if (b.textContent !== t) { b.textContent = t; b.classList.remove('flip'); void b.offsetWidth; b.classList.add('flip'); } });
    }
    var ctrl = document.createElement('div'); ctrl.className = 'kd-ctrl';
    var mk = function (cls, label, html) { var b = document.createElement('button'); b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label); b.innerHTML = html; return b; };
    var prev = mk('kd-nav kd-prev', box.getAttribute('data-kd-prev') || 'Previous', '<span aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="M15 5l-7 7 7 7"/></svg></span>');
    var next = mk('kd-nav kd-next', box.getAttribute('data-kd-next') || 'Next', '<span aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="M9 5l7 7-7 7"/></svg></span>');
    var pp = mk('kd-nav kd-pp', box.getAttribute('data-kd-pause') || 'Pause', '<span aria-hidden="true" class="kd-pp-i"></span>');
    var dots = document.createElement('div'); dots.className = 'kd-dots';
    var dbs = cards.map(function (c, i) { var d = mk('kd-dot', c.getAttribute('aria-label'), ''); d.addEventListener('click', function () { show(i, true); }); dots.appendChild(d); return d; });
    var bar = document.createElement('span'); bar.className = 'kd-timer'; bar.setAttribute('aria-hidden', 'true'); bar.innerHTML = '<i></i>';
    ctrl.appendChild(prev); ctrl.appendChild(dots); ctrl.appendChild(next); ctrl.appendChild(pp);
    list.parentNode.insertBefore(bar, list.nextSibling); list.parentNode.insertBefore(ctrl, bar.nextSibling);
    if (cards.length < 2) { ctrl.hidden = true; bar.hidden = true; }
    function show(i, byUser) {
      var old = cur; cur = (i + cards.length) % cards.length;
      cards.forEach(function (c, k) {
        var on = k === cur; c.classList.toggle('is-on', on); c.classList.toggle('is-out', k === old && !on);
        c.setAttribute('aria-hidden', on ? 'false' : 'true'); if ('inert' in c) c.inert = !on;
      });
      dbs.forEach(function (d, k) { d.setAttribute('aria-current', k === cur ? 'true' : 'false'); });
      list.setAttribute('aria-live', byUser ? 'polite' : 'off');
      tick(); restart();
    }
    function running() { return !userPaused && !hover && cards.length > 1; }
    function restart() {
      clearTimeout(timer); bar.classList.remove('run'); void bar.offsetWidth;
      if (running()) { bar.style.setProperty('--kd-dur', DUR + 'ms'); bar.classList.add('run'); timer = setTimeout(function () { show(cur + 1); }, DUR); }
    }
    prev.addEventListener('click', function () { show(cur - 1, true); });
    next.addEventListener('click', function () { show(cur + 1, true); });
    pp.addEventListener('click', function () {
      userPaused = !userPaused; box.classList.toggle('kd-paused', userPaused);
      pp.setAttribute('aria-label', box.getAttribute(userPaused ? 'data-kd-play' : 'data-kd-pause') || ''); restart();
    });
    box.addEventListener('mouseenter', function () { hover = true; restart(); });
    box.addEventListener('mouseleave', function () { hover = false; restart(); });
    box.addEventListener('focusin', function () { hover = true; restart(); });
    box.addEventListener('focusout', function (e) { if (!box.contains(e.relatedTarget)) { hover = false; restart(); } });
    var sx = null;
    list.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    list.addEventListener('touchend', function (e) {
      if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) < 40) return;
      var fwd = doc.dir === 'rtl' ? dx > 0 : dx < 0; show(cur + (fwd ? 1 : -1), true);
    });
    show(0); setInterval(tick, 1000);
  });
  $$('.kd-table [data-kd-left]').forEach(function (el) {
    var n = daysTo(el.getAttribute('data-kd-date')); el.textContent = n < 0 ? (I.past || '') : (n === 0 ? I.today : (I.days || '{n}').replace('{n}', n));
  });
  var kdf = $('[data-kd-filter]');
  if (kdf) kdf.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return; var v = b.getAttribute('data-v');
    $$('button', kdf).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    $$('.kd-table tbody tr').forEach(function (tr) { tr.hidden = !!v && tr.getAttribute('data-kd-tax') !== v; });
  });
  // E-invoicing phases: mark past and next
  $$('[data-phases]').forEach(function (ol) {
    var next = null;
    $$('[data-date]', ol).forEach(function (li) { var n = daysTo(li.getAttribute('data-date')); if (n < 0) li.classList.add('is-past'); else if (!next) { next = li; li.classList.add('is-next'); } });
  });

  // ---------------------------------------------------------------- table of contents highlight
  var tocLinks = $$('.toc a[href^="#"]');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var tio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          tocLinks.forEach(function (a) { a.classList.remove('is-active'); a.removeAttribute('aria-current'); });
          var a = map[en.target.id]; if (a) { a.classList.add('is-active'); a.setAttribute('aria-current', 'true'); }
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    Object.keys(map).forEach(function (id) { var el = document.getElementById(id); if (el) tio.observe(el); });
  }

  // ---------------------------------------------------------------- insights filter (original)
  var filter = $('[data-filter]');
  if (filter) {
    filter.hidden = false;
    var cards = $$('.article-card[data-category]');
    var status = $('[data-filter-status]');
    filter.addEventListener('click', function (e) {
      var btn = e.target.closest('button[data-filter-value]'); if (!btn) return;
      var v = btn.getAttribute('data-filter-value');
      $$('button', filter).forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
      var n = 0;
      cards.forEach(function (c) { var show = !v || c.getAttribute('data-category') === v; c.hidden = !show; if (show) n++; });
      if (status) status.textContent = ((RO.i18n && RO.i18n.shown) || 'Articles shown: ') + n;
    });
  }

  // ---------------------------------------------------------------- search
  function norm(s) {
    return String(s || '').toLowerCase()
      .replace(/[\u064B-\u065F\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ة/g, 'ه').replace(/[ىی]/g, 'ي').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي').replace(/ک/g, 'ك')
      .normalize('NFKD').replace(/[\u0300-\u036f]/g, '');
  }
  var SYN = { 'vat': ['القيمة المضافة', 'قيمه مضافه'], 'ضريبة القيمة المضافة': ['vat'], 'corporate': ['الشركات'], 'ct': ['ضريبة الشركات'], 'einvoicing': ['الفوترة الإلكترونية', 'e-invoicing'],
    'e-invoice': ['الفوترة الإلكترونية'], 'فاتورة': ['الفوترة'], 'excise': ['الانتقائية'], 'dmtt': ['التكميلية', 'top-up'], 'pillar': ['التكميلية'], 'accounting': ['المحاسبة', 'محاسبي'] };
  var idx = null, loading = null;
  function loadIndex() {
    if (idx) return Promise.resolve(idx);
    if (loading) return loading;
    var langs = RO.search || [RO.lang];
    loading = Promise.all(langs.map(function (l) {
      return fetch(RO.root + 'assets/data/search-' + l + '.json').then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; })
        .then(function (arr) { return arr.map(function (e) { e.l = l; e._t = norm(e.t); e._b = norm(e.t + ' ' + e.d + ' ' + e.k + ' ' + e.x); return e; }); });
    })).then(function (all) { idx = [].concat.apply([], all); return idx; });
    return loading;
  }
  function runSearch(q) {
    var nq = norm(q).trim(); if (!nq) return [];
    var terms = nq.split(/\s+/).filter(Boolean);
    var extra = []; Object.keys(SYN).forEach(function (k) { if (nq.indexOf(norm(k)) > -1) extra = extra.concat(SYN[k].map(norm)); });
    var res = [];
    idx.forEach(function (e) {
      var s = 0;
      terms.forEach(function (t) { if (e._t.indexOf(t) > -1) s += 6; else if (e._b.indexOf(t) > -1) s += 2; else s -= 4; });
      if (e._t.indexOf(nq) > -1) s += 10;
      extra.forEach(function (t) { if (e._b.indexOf(t) > -1) s += 3; });
      if (e.l !== RO.lang) s -= 3;
      if (s > 0) res.push({ e: e, s: s });
    });
    res.sort(function (a, b) { return b.s - a.s; });
    return res.slice(0, 12).map(function (r) { return r.e; });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function hl(text, q) {
    var out = esc(text); var terms = q.trim().split(/\s+/).filter(function (t) { return t.length > 1; });
    terms.forEach(function (t) { try { out = out.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi'), '<mark>$1</mark>'); } catch (e) {} });
    return out;
  }
  function render(list, results, q) {
    list.innerHTML = results.map(function (e) {
      var other = e.l !== RO.lang ? '<span class="sr-lang" lang="' + e.l + '">' + e.l.toUpperCase() + '</span>' : '';
      return '<li><a href="' + RO.root + e.u + '"' + (e.l !== RO.lang ? ' hreflang="' + e.l + '"' : '') + '><span class="sr-kind">' + esc(e.k || '') + other + '</span><span class="sr-title"' + (e.l !== RO.lang ? ' lang="' + e.l + '"' : '') + '>' + hl(e.t, q) + '</span><span class="sr-desc">' + hl(e.d, q) + '</span></a></li>';
    }).join('');
  }
  var dlg = $('[data-search-dialog]');
  if (dlg) {
    var input = $('[data-search-input]', dlg), list = $('[data-search-results]', dlg), empty = $('[data-search-empty]', dlg),
      trending = $('[data-search-trending]', dlg), statusEl = $('[data-search-status]', dlg), opener = null, timer;
    var update = function () {
      var q = input.value;
      loadIndex().then(function () {
        var r = runSearch(q);
        trending.hidden = !!q.trim(); render(list, r, q);
        empty.hidden = !q.trim() || r.length > 0;
        statusEl.textContent = q.trim() ? (I.count || '{n}').replace('{n}', r.length) : '';
      });
    };
    var openSearch = function (e) {
      opener = e && e.currentTarget; loadIndex();
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
      input.focus(); if (input.value) update();
    };
    $$('[data-search-open]').forEach(function (b) { b.addEventListener('click', openSearch); });
    $('[data-search-close]', dlg).addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dlg.open) { e.preventDefault(); dlg.close(); } });
    dlg.addEventListener('close', function () { if (opener) opener.focus(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(update, 90); });
    $$('[data-search-term]', dlg).forEach(function (c) { c.addEventListener('click', function () { input.value = c.getAttribute('data-search-term'); update(); input.focus(); }); });
    input.addEventListener('keydown', function (e) {
      var links = $$('a', list); if (!links.length) return;
      if (e.key === 'ArrowDown') { e.preventDefault(); links[0].focus(); }
    });
    list.addEventListener('keydown', function (e) {
      var links = $$('a', list); var i = links.indexOf(document.activeElement);
      if (e.key === 'ArrowDown' && i < links.length - 1) { e.preventDefault(); links[i + 1].focus(); }
      if (e.key === 'ArrowUp') { e.preventDefault(); if (i > 0) links[i - 1].focus(); else input.focus(); }
    });
    $('[data-search-form]', dlg).addEventListener('submit', function (e) {
      var first = $('a', list); if (first) { e.preventDefault(); location.href = first.href; }
    });
    document.addEventListener('keydown', function (e) {
      if ((e.key === '/' && !/input|textarea|select/i.test((document.activeElement || {}).tagName || '')) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) { e.preventDefault(); openSearch(); }
    });
  }
  var sp = $('[data-search-page]');
  if (sp) {
    var spi = $('[data-search-page-input]'), spl = $('[data-search-page-results]'), sps = $('[data-search-page-status]');
    var q0 = new URLSearchParams(location.search).get('q') || ''; spi.value = q0;
    var go = function () { loadIndex().then(function () { var r = runSearch(spi.value); render(spl, r, spi.value); sps.textContent = spi.value.trim() ? (I.count || '{n}').replace('{n}', r.length) : ''; }); };
    if (q0) go();
    spi.addEventListener('input', function () { clearTimeout(sp._t); sp._t = setTimeout(go, 120); });
    sp.addEventListener('submit', function (e) { e.preventDefault(); history.replaceState(null, '', '?q=' + encodeURIComponent(spi.value)); go(); });
  }

  // Package buttons preselect the service in the enquiry form below, and the field glows so the visitor sees what changed.
  $$('[data-pick-service]').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-pick-service'); var sel = $('#enquire select[name="service"]'); if (!sel) return;
      for (var i = 0; i < sel.options.length; i++) { if (sel.options[i].value === v) { sel.selectedIndex = i; break; } }
      var field = sel.closest('.field') || sel.parentNode; field.classList.remove('is-picked'); void field.offsetWidth; field.classList.add('is-picked');
      clearTimeout(field._t); field._t = setTimeout(function () { field.classList.remove('is-picked'); }, 3200);
    });
  });

  // ---------------------------------------------------------------- pricing micro-interactions
  // A soft light follows the pointer across a plan card; hovering or focusing a plan highlights its column in the comparison.
  $$('[data-plans]').forEach(function (list) {
    var sec = list.closest('section'); var table = sec && $('.pm-table', sec);
    $$('.pk-plan', list).forEach(function (card) {
      var col = card.getAttribute('data-col');
      card.addEventListener('pointermove', function (e) {
        var r = card.getBoundingClientRect(); card.style.setProperty('--mx', (e.clientX - r.left) + 'px'); card.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
      function mark(on) { if (!table) return; $$('[data-col="' + col + '"]', table).forEach(function (c) { c.classList.toggle('is-focus', on); }); }
      card.addEventListener('pointerenter', function () { mark(true); }); card.addEventListener('pointerleave', function () { mark(false); });
      card.addEventListener('focusin', function () { mark(true); }); card.addEventListener('focusout', function () { mark(false); });
    });
  });
  // Pressed buttons ripple from the point of contact.
  document.addEventListener('pointerdown', function (e) {
    var b = e.target.closest && e.target.closest('.btn'); if (!b || reduceMotion() || b.disabled) return;
    var r = b.getBoundingClientRect(); var s = document.createElement('span'); s.className = 'btn-ripple';
    s.style.left = (e.clientX - r.left) + 'px'; s.style.top = (e.clientY - r.top) + 'px'; b.appendChild(s);
    setTimeout(function () { s.remove(); }, 700);
  });

  // ---------------------------------------------------------------- enquiry forms (validation, spam guard, CRM / WhatsApp hand-off)
  // Remember campaign parameters for the session so leads can be attributed in the CRM.
  var UTM_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid'];
  try {
    var qs = new URLSearchParams(location.search), seen = JSON.parse(sessionStorage.getItem('ro-utm') || '{}');
    UTM_KEYS.forEach(function (k) { if (qs.get(k)) seen[k] = qs.get(k); });
    if (!seen.landing_page) seen.landing_page = location.pathname;
    if (!seen.referrer && document.referrer && document.referrer.indexOf(location.host) < 0) seen.referrer = document.referrer;
    sessionStorage.setItem('ro-utm', JSON.stringify(seen));
  } catch (e) {}
  var F = RO.form || {};
  var emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var phoneRe = /^\+?[0-9\s\-()]{7,20}$/;
  var loadedAt = Date.now();
  $$('[data-enquiry-form]').forEach(function (form) {
    var summary = $('.form-summary', form);
    var statusEl = $('.form-status', form);
    var submitBtn = $('[type="submit"]', form);
    function setError(name, msg) {
      var wrap = form.querySelector('[data-field="' + name + '"]'); if (!wrap) return;
      var err = $('.field-error', wrap); var input = $('input, select, textarea', wrap);
      wrap.classList.toggle('has-error', !!msg);
      if (err) { err.textContent = msg || ''; err.hidden = !msg; }
      if (input) { if (msg) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid'); }
    }
    function validate() {
      var errs = [];
      var v = function (n) { var el = form.elements[n]; return el ? String(el.value || '').trim() : ''; };
      var has = function (n) { return !!form.querySelector('[data-field="' + n + '"]'); };
      var check = function (name, msg) { if (!has(name)) return; setError(name, msg); if (msg) errs.push(name); };
      check('name', v('name') ? '' : F.required);
      var m = v('mobile'); check('mobile', !m ? F.required : (phoneRe.test(m) ? '' : F.phone));
      var em = v('email'); check('email', !em ? F.required : (emailRe.test(em) ? '' : F.email));
      check('service', v('service') ? '' : F.required);
      check('message', v('message') ? '' : F.required);
      check('consent', form.elements.consent && form.elements.consent.checked ? '' : F.consent);
      return errs;
    }
    form.addEventListener('input', function (e) { var wrap = e.target.closest('.field.has-error'); if (wrap) setError(wrap.getAttribute('data-field'), ''); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      statusEl.textContent = ''; statusEl.className = 'form-status';
      var errs = validate();
      if (errs.length) {
        if (summary) { summary.textContent = F.summary; summary.hidden = false; summary.focus(); }
        var first = form.querySelector('[aria-invalid="true"]'); if (first) setTimeout(function () { first.focus(); }, 50);
        return;
      }
      if (summary) summary.hidden = true;
      // Spam guard: hidden honeypot filled, or submitted implausibly fast.
      var hp = form.elements.company_website;
      if ((hp && hp.value) || Date.now() - loadedAt < 2500) { statusEl.className = 'form-status is-info'; statusEl.textContent = F.success || ''; form.reset(); return; }
      var fd = new FormData(form); var payload = {};
      fd.forEach(function (val, key) { if (key !== 'company_website') payload[key] = String(val); });
      payload.consent = true; payload.language = RO.lang; payload.page = location.pathname;
      payload.source = 'website'; payload.form_id = form.id || form.getAttribute('data-enquiry-form') || 'enquiry';
      payload.submitted_at = new Date().toISOString();
      try { var attr = JSON.parse(sessionStorage.getItem('ro-utm') || '{}'); Object.keys(attr).forEach(function (k) { payload[k] = attr[k]; }); } catch (e2) {}
      (window.dataLayer = window.dataLayer || []).push({ event: 'lead_submit', lead_service: payload.service || '', lead_language: RO.lang });
      if (RO.endpoint) {
        var label = submitBtn.innerHTML; submitBtn.disabled = true; submitBtn.textContent = F.sending;
        var asForm = RO.endpointFormat === 'form';
        fetch(RO.endpoint, { method: 'POST', headers: { 'Content-Type': asForm ? 'application/x-www-form-urlencoded' : 'application/json', Accept: 'application/json' },
          body: asForm ? new URLSearchParams(payload).toString() : JSON.stringify(payload) })
          .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); })
          .then(function () { form.reset(); statusEl.className = 'form-status is-success'; statusEl.textContent = F.success; })
          .catch(function () { statusEl.className = 'form-status is-error'; statusEl.textContent = F.error; })
          .then(function () { submitBtn.disabled = false; submitBtn.innerHTML = label; });
        return;
      }
      var lines = [F.waIntro, ''];
      $$('[data-field]', form).forEach(function (wrap) {
        var name = wrap.getAttribute('data-field'); if (name === 'consent') return;
        var labelEl = $('label, legend', wrap); var value = payload[name]; if (!value) return;
        lines.push((labelEl ? labelEl.childNodes[0].textContent.trim() : name) + ': ' + value);
      });
      window.open('https://wa.me/' + RO.whatsapp + '?text=' + encodeURIComponent(lines.join('\n')), '_blank', 'noopener');
      statusEl.className = 'form-status is-info'; statusEl.textContent = F.whatsappOpened;
    });
  });
})();
