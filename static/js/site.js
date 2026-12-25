/* ROInsight website: the only script (loaded with defer, no libraries).
   Header shadow, mega menus, mobile drawer, product-tour tabs (panels after the first are <template>s,
   inserted on first open), reveal on scroll, hero particles, report-area carousel, catalogue search, campaign fields and the Turnstile check on lead forms. */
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

  /* theme: light / dark toggle, remembered; follows the system until the visitor chooses */
  d.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var dark = !d.documentElement.classList.contains('dark');
      d.documentElement.classList.toggle('dark', dark);
      try { localStorage.setItem('theme', dark ? 'dark' : 'light'); } catch (e) { /* storage blocked */ }
      btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
    });
    btn.setAttribute('aria-pressed', d.documentElement.classList.contains('dark') ? 'true' : 'false');
  });

  /* stagger: children of [data-stagger] reveal one after another */
  d.querySelectorAll('[data-stagger]').forEach(function (box) {
    Array.prototype.forEach.call(box.querySelectorAll('.reveal'), function (el, i) { el.style.setProperty('--d', Math.min(i, 8) * 90 + 'ms'); });
  });

  /* reveal on scroll */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }) : null;
  /* product pictures loop while on screen and pause off screen (.frame.is-live, assets/site.css "motion") */
  var liveIo = 'IntersectionObserver' in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { en.target.classList.toggle('is-live', en.isIntersecting); });
  }, { threshold: 0.15 }) : null;
  function watch(root) {
    root.querySelectorAll('.reveal:not(.is-in)').forEach(function (el) { if (io) io.observe(el); else el.classList.add('is-in'); });
    root.querySelectorAll('.frame:not([data-live])').forEach(function (el) {
      el.setAttribute('data-live', '');
      if (liveIo) liveIo.observe(el); else el.classList.add('is-live');
    });
  }
  watch(d);

  /* lazy pictures: <template data-lazy-view> is filled in shortly before it scrolls into view */
  function fillTemplate(tpl) { var box = tpl.parentNode; box.insertBefore(tpl.content.cloneNode(true), tpl); tpl.remove(); watch(box); }
  var lazyIo = 'IntersectionObserver' in window ? new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      lazyIo.unobserve(en.target);
      var tpl = en.target._tpl; en.target.remove(); fillTemplate(tpl);
    });
  }, { rootMargin: '600px 0px' }) : null;
  d.querySelectorAll('template[data-lazy-view]').forEach(function (tpl) {
    if (!lazyIo) { fillTemplate(tpl); return; }
    var marker = d.createElement('span');
    marker.style.display = 'block';
    marker._tpl = tpl;
    tpl.parentNode.insertBefore(marker, tpl);
    lazyIo.observe(marker);
  });

  /* home hero: drifting dots joined by lines, in the accent colour. Moves away from the pointer, a click adds a few.
     Runs only while the hero is on screen and the tab is visible; still for reduced motion. */
  var pc = d.querySelector('canvas[data-particles]');
  if (pc && pc.getContext) {
    var hero = pc.parentNode, cx = pc.getContext('2d'), dots = [], W = 0, H = 0, raf = 0, seen = true, tick = 0;
    var mouse = { x: -9999, y: -9999 }, rgb = '1,87,155';
    var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var colour = function () {
      var m = /#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})/i.exec(getComputedStyle(pc).getPropertyValue('--accent'));
      if (m) rgb = [1, 2, 3].map(function (i) { return parseInt(m[i], 16); }).join(',');
    };
    var make = function (x, y) {
      var a = Math.random() * Math.PI * 2, v = 0.2 + Math.random() * 0.5;
      return { x: x, y: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: 1 + Math.random() * 2 };
    };
    var size = function () {
      var r = pc.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = r.width; H = r.height; pc.width = W * dpr; pc.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var want = Math.round(Math.min(W < 640 ? 45 : 120, W * H / 12000));
      while (dots.length < want) dots.push(make(Math.random() * W, Math.random() * H));
      dots.length = want;
      if (still) draw();
    };
    var draw = function () {
      if (tick++ % 60 === 0) colour();
      cx.clearRect(0, 0, W, H);
      var i, j, a, b, dx, dy, q;
      for (i = 0; i < dots.length; i++) {
        a = dots[i];
        if (!still) {
          dx = a.x - mouse.x; dy = a.y - mouse.y; q = Math.sqrt(dx * dx + dy * dy);
          if (q > 0 && q < 130) { q = (130 - q) / 130 * 3 / q; a.x += dx * q; a.y += dy * q; }
          a.x += a.vx; a.y += a.vy;
          if (a.x < -10) a.x = W + 10; else if (a.x > W + 10) a.x = -10;
          if (a.y < -10) a.y = H + 10; else if (a.y > H + 10) a.y = -10;
        }
      }
      cx.lineWidth = 1;
      for (i = 0; i < dots.length; i++) {
        a = dots[i];
        for (j = i + 1; j < dots.length; j++) {
          b = dots[j]; dx = a.x - b.x; dy = a.y - b.y; q = dx * dx + dy * dy;
          if (q < 21025) {
            cx.strokeStyle = 'rgba(' + rgb + ',' + (0.32 * (1 - Math.sqrt(q) / 145)).toFixed(3) + ')';
            cx.beginPath(); cx.moveTo(a.x, a.y); cx.lineTo(b.x, b.y); cx.stroke();
          }
        }
      }
      cx.fillStyle = 'rgba(' + rgb + ',.7)';
      for (i = 0; i < dots.length; i++) { a = dots[i]; cx.beginPath(); cx.arc(a.x, a.y, a.r, 0, 6.2832); cx.fill(); }
    };
    var loop = function () { raf = 0; if (!seen || d.hidden) return; draw(); raf = requestAnimationFrame(loop); };
    var go = function () { if (!still && !raf && seen && !d.hidden) raf = requestAnimationFrame(loop); };
    size(); colour(); draw();
    window.addEventListener('resize', size);
    d.addEventListener('visibilitychange', go);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; go(); }).observe(hero);
    hero.addEventListener('pointermove', function (e) { var r = pc.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; });
    hero.addEventListener('pointerleave', function () { mouse.x = mouse.y = -9999; });
    hero.addEventListener('pointerdown', function (e) {
      if (still || e.target.closest('a,button,input,textarea,select,label,summary')) return;
      var r = pc.getBoundingClientRect();
      for (var k = 0; k < 4; k++) dots.push(make(e.clientX - r.left, e.clientY - r.top));
      if (dots.length > 160) dots.splice(0, dots.length - 160);
    });
    /* the theme button changes --accent: repaint at once */
    new MutationObserver(function () { colour(); if (still) draw(); }).observe(d.documentElement, { attributes: true, attributeFilter: ['class'] });
    go();
  }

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
          if (tpl) { tpl.parentNode.insertBefore(tpl.content.cloneNode(true), tpl); tpl.remove(); watch(panel); }   /* in place: the template may sit deep in the panel's layout */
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

  /* team chips: one pressed at a time; calls onPick(team) with "" for all */
  function chips(root, onPick) {
    var all = root.querySelectorAll('[data-team]');
    all.forEach(function (c) {
      c.addEventListener('click', function () {
        all.forEach(function (o) { o.setAttribute('aria-pressed', o === c ? 'true' : 'false'); });
        onPick(c.getAttribute('data-team'));
      });
    });
  }
  function hasTeam(el, team) { return !team || (' ' + el.getAttribute('data-teams') + ' ').indexOf(' ' + team + ' ') > -1; }

  /* report-area carousel: native scroll-snap; buttons move one card; works in RTL */
  d.querySelectorAll('[data-carousel]').forEach(function (box) {
    var track = box.querySelector('[data-track]');
    var prev = box.querySelector('[data-prev]'), next = box.querySelector('[data-next]');
    var rtl = getComputedStyle(track).direction === 'rtl';
    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function step() {
      var card = track.querySelector('.area-card:not([hidden])');
      return card ? card.getBoundingClientRect().width + 16 : track.clientWidth * 0.8;
    }
    function update() {
      var pos = Math.abs(track.scrollLeft), max = track.scrollWidth - track.clientWidth - 2;
      prev.disabled = pos <= 2;
      next.disabled = pos >= max;
    }
    function move(dir) { track.scrollBy({ left: dir * step() * (rtl ? -1 : 1), behavior: reduced ? 'auto' : 'smooth' }); }
    prev.addEventListener('click', function () { move(-1); });
    next.addEventListener('click', function () { move(1); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); move(rtl ? -1 : 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); move(rtl ? 1 : -1); }
    });
    track.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    chips(box, function (team) {
      track.querySelectorAll('.area-card').forEach(function (c) { c.hidden = !hasTeam(c, team); });
      track.scrollLeft = 0;
      update();
    });
    update();
  });

  /* report catalogue: search and team filter; #area-… opens that area */
  d.querySelectorAll('[data-catalog]').forEach(function (box) {
    var input = box.querySelector('[data-catalog-search]');
    var status = box.querySelector('[data-catalog-status]');
    var empty = box.querySelector('[data-catalog-empty]');
    var areas = Array.prototype.slice.call(box.querySelectorAll('details[data-teams]'));
    var team = '';
    var fold = function (s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ًͯ-ْ]/g, ''); };
    areas.forEach(function (a) {
      a._text = fold(a.querySelector('summary').textContent);
      a.querySelectorAll('[data-report]').forEach(function (r) { r._text = fold(r.textContent); });
    });
    function apply() {
      var words = fold(input.value).trim().split(/\s+/).filter(Boolean);
      var match = function (t) { return words.every(function (w) { return t.indexOf(w) > -1; }); };
      var shown = 0, areasShown = 0;
      areas.forEach(function (a) {
        var reports = a.querySelectorAll('[data-report]');
        var areaHit = words.length && match(a._text);
        var n = 0;
        reports.forEach(function (r) { var on = !words.length || areaHit || match(r._text); r.hidden = !on; if (on) n++; });
        var visible = hasTeam(a, team) && n > 0;
        a.hidden = !visible;
        if (visible) { shown += n; areasShown++; }
        if (words.length) a.open = visible;
      });
      empty.classList.toggle('hidden', areasShown > 0);
      status.textContent = (words.length || team) ? shown + ' ' + status.getAttribute('data-label') : '';
    }
    var timer;
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(apply, 120); });
    chips(box, function (t) { team = t; apply(); });
    function openHash() {
      var el = location.hash && d.getElementById(location.hash.slice(1));
      if (el && el.tagName === 'DETAILS' && box.contains(el)) { el.hidden = false; el.open = true; el.scrollIntoView({ block: 'start' }); }
    }
    window.addEventListener('hashchange', openHash);
    openHash();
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
  /* one send per lead form: once it is on its way the button stays off, so a second click cannot send it again
     (with Turnstile, a second send reuses a token Cloudflare accepts only once). Back/forward cache: unlocked again. */
  function lockForm(f) {
    f.setAttribute('data-sending', '');
    f.setAttribute('aria-busy', 'true');
    var b = f.querySelector('button[type=submit]');
    if (b) b.disabled = true;
  }
  d.querySelectorAll('form[data-lead-form]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (f.hasAttribute('data-sending')) { e.preventDefault(); e.stopImmediatePropagation(); }
    }, true);
  });
  window.addEventListener('pageshow', function (e) {
    if (!e.persisted) return;
    d.querySelectorAll('form[data-sending]').forEach(function (f) {
      f.removeAttribute('data-sending'); f.removeAttribute('aria-busy');
      var b = f.querySelector('button[type=submit]');
      if (b) b.disabled = false;
    });
  });
  /* Cloudflare Turnstile (only when a site key is set): Cloudflare's script loads when the visitor first touches a
     form and the check runs in the background (managed widget, shown only if Cloudflare needs a click). The form is
     sent as soon as a token exists. If the script cannot load, the form is sent after 8 s without a token and the
     server answers with a message instead of the page hanging. */
  var tsQueue = [], tsLoading = false;
  function turnstileReady(fn) {
    if (window.turnstile) { fn(); return; }
    tsQueue.push(fn);
    if (tsLoading) return;
    tsLoading = true;
    window.zyTurnstileLoaded = function () { tsQueue.splice(0).forEach(function (f) { f(); }); };
    var s = d.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=zyTurnstileLoaded';
    s.async = true;
    d.head.appendChild(s);
  }
  d.querySelectorAll('form[data-turnstile]').forEach(function (f) {
    var box = f.querySelector('[data-turnstile-box]'), widget = null, pending = false;
    var button = f.querySelector('button[type=submit]');
    var token = function () { var i = f.querySelector('input[name="cf-turnstile-response"]'); return i ? i.value : ''; };
    var send = function () { if (!pending) return; pending = false; lockForm(f); f.submit(); };
    var start = function () {
      if (widget !== null || !box) return;
      widget = false;
      turnstileReady(function () {
        widget = window.turnstile.render(box, {
          sitekey: f.getAttribute('data-turnstile'),
          action: f.getAttribute('data-turnstile-action') || 'lead',
          appearance: 'interaction-only',
          theme: d.documentElement.classList.contains('dark') ? 'dark' : 'light',
          callback: send,
          'error-callback': function () { if (button) button.disabled = false; pending = false; }
        });
      });
    };
    f.addEventListener('focusin', start);
    f.addEventListener('submit', function (e) {
      if (token()) return;   // already checked: send as normal
      e.preventDefault();
      start();
      pending = true;
      if (button) button.disabled = true;
      setTimeout(function () {
        if (!pending) return;
        if (!window.turnstile) { send(); return; }   // script blocked or down: the server explains
        if (button) button.disabled = false;         // a click is needed in the box; callback sends the form
      }, 8000);
    });
  });
  /* runs after the Turnstile handler: lock the forms that are really being sent now */
  d.querySelectorAll('form[data-lead-form]').forEach(function (f) {
    f.addEventListener('submit', function (e) { if (!e.defaultPrevented) lockForm(f); });
  });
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
