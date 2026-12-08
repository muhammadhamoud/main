/* Zyenth website: the only script (loaded with defer, no libraries).
   Header shadow, mega menus, mobile drawer, product-tour tabs (panels after the first are <template>s,
   inserted on first open), reveal on scroll, and campaign fields on lead forms. */
(function () {
  'use strict';
  var d = document;

  /* header: solid once the page scrolls */
  var header = d.querySelector('[data-header]');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* mega menus: hover on a mouse, click on touch and keyboard; Esc and outside click close */
  var buttons = d.querySelectorAll('[data-mega]');
  var openId = null, closeTimer = null;
  function setOpen(id) {
    openId = id;
    buttons.forEach(function (b) {
      var on = b.getAttribute('data-mega') === id;
      b.setAttribute('aria-expanded', on ? 'true' : 'false');
      var panel = d.getElementById(b.getAttribute('data-mega'));
      if (panel) panel.classList.toggle('is-open', on);
    });
  }
  buttons.forEach(function (b) {
    var id = b.getAttribute('data-mega');
    var panel = d.getElementById(id);
    b.addEventListener('click', function (e) { e.stopPropagation(); setOpen(openId === id ? null : id); });
    var enter = function (e) { if (e.pointerType !== 'mouse') return; clearTimeout(closeTimer); setOpen(id); };
    var leave = function (e) { if (e.pointerType !== 'mouse') return; closeTimer = setTimeout(function () { if (openId === id) setOpen(null); }, 160); };
    b.addEventListener('pointerenter', enter);
    b.addEventListener('pointerleave', leave);
    if (panel) { panel.addEventListener('pointerenter', enter); panel.addEventListener('pointerleave', leave); }
  });
  d.addEventListener('click', function (e) { if (openId && !e.target.closest('[data-mega-panel]')) setOpen(null); });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (openId) { var btn = d.querySelector('[data-mega="' + openId + '"]'); setOpen(null); if (btn) btn.focus(); }
    closeDrawer();
  });

  /* mobile drawer */
  var drawer = d.querySelector('[data-drawer]');
  var opener = d.querySelector('[data-drawer-open]');
  function closeDrawer() {
    if (!drawer || drawer.classList.contains('hidden')) return;
    drawer.classList.add('hidden');
    d.body.style.overflow = '';
    if (opener) { opener.setAttribute('aria-expanded', 'false'); opener.focus(); }
  }
  if (drawer && opener) {
    opener.addEventListener('click', function () {
      drawer.classList.remove('hidden');
      d.body.style.overflow = 'hidden';
      opener.setAttribute('aria-expanded', 'true');
      var first = drawer.querySelector('a, button'); if (first) first.focus();
    });
    drawer.querySelectorAll('[data-drawer-close], [data-drawer-link]').forEach(function (el) { el.addEventListener('click', closeDrawer); });
  }

  /* reveal on scroll */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }) : null;
  function watch(root) {
    root.querySelectorAll('.reveal:not(.is-in)').forEach(function (el) { if (io) io.observe(el); else el.classList.add('is-in'); });
  }
  watch(d);

  /* tabs (product tour): lazy panels, arrow keys */
  d.querySelectorAll('[data-tabs]').forEach(function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll('[data-tab]'));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var panel = d.getElementById(t.getAttribute('aria-controls'));
        if (!panel) return;
        if (on) {
          var tpl = panel.querySelector('template[data-lazy]');
          if (tpl) { panel.appendChild(tpl.content.cloneNode(true)); tpl.remove(); watch(panel); }
        }
        panel.hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t); });
      t.addEventListener('keydown', function (e) {
        var k = e.key, n = null;
        if (k === 'ArrowDown' || k === 'ArrowRight') n = tabs[(i + 1) % tabs.length];
        if (k === 'ArrowUp' || k === 'ArrowLeft') n = tabs[(i - 1 + tabs.length) % tabs.length];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
  });

  /* lead forms: page, referrer and campaign (utm_*) travel with the request */
  var form = d.querySelector('form[data-lead-form]');
  if (form) {
    var params = new URLSearchParams(location.search);
    var stored = {};
    try { stored = JSON.parse(sessionStorage.getItem('zy-utm') || '{}'); } catch (e) { /* private mode */ }
    ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) { if (params.get(k)) stored[k] = params.get(k); });
    var put = function (name, value) {
      var input = form.querySelector('input[name="' + name + '"]');
      if (input && value) input.value = value.slice(0, 240);
    };
    Object.keys(stored).forEach(function (k) { put(k, stored[k]); });
    put('source_page', sessionStorage.getItem('zy-landing') || location.pathname);
    put('referrer', sessionStorage.getItem('zy-ref') || d.referrer);
  }
  /* remember where the visit started, so the demo form knows which page brought the visitor */
  try {
    if (!sessionStorage.getItem('zy-landing')) {
      sessionStorage.setItem('zy-landing', location.pathname);
      if (d.referrer && d.referrer.indexOf(location.host) === -1) sessionStorage.setItem('zy-ref', d.referrer);
    }
    var p = new URLSearchParams(location.search), utm = {};
    ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) { if (p.get(k)) utm[k] = p.get(k); });
    if (Object.keys(utm).length) sessionStorage.setItem('zy-utm', JSON.stringify(utm));
  } catch (e) { /* storage blocked */ }
})();
