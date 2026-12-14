/* Road One — progressive enhancements. The site works without JavaScript. */
(function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.add('js');
  var RO = window.RO || {};
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Remember the visitor's language choice for the root entry page.
  try { localStorage.setItem('ro-lang', RO.lang || 'ar'); } catch (e) {}
  document.querySelectorAll('[data-lang-switch]').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('ro-lang', a.getAttribute('data-lang-switch')); } catch (e) {} });
  });

  // Sticky header shadow
  var header = document.querySelector('[data-header]');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  }

  // Mobile menu
  var toggle = document.querySelector('[data-menu-toggle]');
  var nav = document.querySelector('[data-nav]');
  if (toggle && nav) {
    var setOpen = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
    };
    toggle.addEventListener('click', function () { setOpen(toggle.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { setOpen(false); toggle.focus(); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 1080) setOpen(false); });
  }

  // Reveal on scroll
  var reveals = document.querySelectorAll('.reveal');
  if (!reduceMotion && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
  }

  // Article table of contents: highlight current section
  var tocLinks = document.querySelectorAll('.toc a[href^="#"]');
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

  // Insights filter
  var filter = document.querySelector('[data-filter]');
  if (filter) {
    filter.hidden = false;
    var cards = document.querySelectorAll('.article-card[data-category]');
    var status = document.querySelector('[data-filter-status]');
    filter.addEventListener('click', function (e) {
      var btn = e.target.closest('button[data-filter-value]'); if (!btn) return;
      var v = btn.getAttribute('data-filter-value');
      filter.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
      var n = 0;
      cards.forEach(function (c) { var show = !v || c.getAttribute('data-category') === v; c.hidden = !show; if (show) n++; });
      if (status) status.textContent = (RO.lang === 'ar' ? 'عدد المقالات المعروضة: ' : 'Articles shown: ') + n;
    });
  }

  // Enquiry forms
  var F = RO.form || {};
  var emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var phoneRe = /^\+?[0-9\s\-()]{7,20}$/;

  document.querySelectorAll('[data-enquiry-form]').forEach(function (form) {
    var summary = form.querySelector('.form-summary');
    var statusEl = form.querySelector('.form-status');
    var submitBtn = form.querySelector('[type="submit"]');

    function setError(name, msg) {
      var wrap = form.querySelector('[data-field="' + name + '"]'); if (!wrap) return;
      var err = wrap.querySelector('.field-error');
      var input = wrap.querySelector('input, select, textarea');
      wrap.classList.toggle('has-error', !!msg);
      if (err) { err.textContent = msg || ''; err.hidden = !msg; }
      if (input) { if (msg) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid'); }
    }

    function validate() {
      var errs = [];
      var v = function (n) { var el = form.elements[n]; return el ? String(el.value || '').trim() : ''; };
      var check = function (name, msg) { setError(name, msg); if (msg) errs.push(name); };
      check('name', v('name') ? '' : F.required);
      var m = v('mobile'); check('mobile', !m ? F.required : (phoneRe.test(m) ? '' : F.phone));
      var em = v('email'); check('email', !em ? F.required : (emailRe.test(em) ? '' : F.email));
      check('service', v('service') ? '' : F.required);
      check('message', v('message') ? '' : F.required);
      check('consent', form.elements.consent && form.elements.consent.checked ? '' : F.consent);
      return errs;
    }

    form.addEventListener('input', function (e) {
      var wrap = e.target.closest('.field.has-error'); if (wrap) setError(wrap.getAttribute('data-field'), '');
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      statusEl.textContent = ''; statusEl.className = 'form-status';
      if (!RO.endpoint && !RO.whatsapp) return; // not connected: button is disabled and a notice explains why
      var errs = validate();
      if (errs.length) {
        summary.textContent = F.summary; summary.hidden = false; summary.focus();
        var first = form.querySelector('[aria-invalid="true"]'); if (first) setTimeout(function () { first.focus(); }, 50);
        return;
      }
      summary.hidden = true;
      var fd = new FormData(form);
      var payload = {};
      fd.forEach(function (val, key) { payload[key] = String(val); });
      payload.consent = true; payload.language = RO.lang; payload.page = location.pathname;

      if (RO.endpoint) {
        var label = submitBtn.innerHTML;
        submitBtn.disabled = true; submitBtn.textContent = F.sending;
        fetch(RO.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(payload) })
          .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); })
          .then(function () { form.reset(); statusEl.className = 'form-status is-success'; statusEl.textContent = F.success; })
          .catch(function () { statusEl.className = 'form-status is-error'; statusEl.textContent = F.error; })
          .finally(function () { submitBtn.disabled = false; submitBtn.innerHTML = label; });
        return;
      }

      // WhatsApp hand-off: compose the request; the visitor sends it from WhatsApp.
      var lines = [F.waIntro, ''];
      form.querySelectorAll('[data-field]').forEach(function (wrap) {
        var name = wrap.getAttribute('data-field'); if (name === 'consent') return;
        var labelEl = wrap.querySelector('label, legend');
        var value = payload[name]; if (!value) return;
        lines.push((labelEl ? labelEl.childNodes[0].textContent.trim() : name) + ': ' + value);
      });
      var url = 'https://wa.me/' + RO.whatsapp + '?text=' + encodeURIComponent(lines.join('\n'));
      window.open(url, '_blank', 'noopener');
      statusEl.className = 'form-status is-info'; statusEl.textContent = F.whatsappOpened;
    });
  });
})();
