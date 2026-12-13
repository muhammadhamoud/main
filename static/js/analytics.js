/* ROInsight website: GA4 and Microsoft Clarity, loaded only after the visitor accepts analytics cookies.
   Included by base.html only when GA4_MEASUREMENT_ID or CLARITY_PROJECT_ID is set in .env (ids come as data-*).
   Before a choice nothing is loaded and nothing is sent; zyTrack(name, params) calls (e.g. the lead event on /thanks/)
   wait in window.zyQ and go to GA4 (event) and Clarity (custom event) only once the visitor accepts. The choice is kept in localStorage 'analytics-consent'
   ("granted|denied:<time>") and asked again after data-days. Rejecting later deletes the analytics cookies. */
(function () {
  'use strict';
  var d = document, w = window;
  var me = d.currentScript;
  var ga4 = me.getAttribute('data-ga4'), clarity = me.getAttribute('data-clarity');
  var days = parseInt(me.getAttribute('data-days'), 10) || 365;
  var KEY = 'analytics-consent', loaded = false;

  function read() {
    try {
      var v = (localStorage.getItem(KEY) || '').split(':');
      if ((v[0] === 'granted' || v[0] === 'denied') && Date.now() - Number(v[1]) < days * 864e5) return v[0];
    } catch (e) { /* storage blocked: ask on every page, load nothing */ }
    return null;
  }

  function addScript(src) {
    var s = d.createElement('script'); s.async = true; s.src = src; d.head.appendChild(s);
  }

  function load() {
    if (loaded) return;
    loaded = true;
    if (ga4) {
      gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
      gtag('js', new Date());
      gtag('config', ga4);
      addScript('https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ga4));
    }
    if (clarity) {
      w.clarity = w.clarity || function () { (w.clarity.q = w.clarity.q || []).push(arguments); };
      w.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
      addScript('https://www.clarity.ms/tag/' + encodeURIComponent(clarity));
    }
    var send = function (name, params) {
      if (ga4) gtag('event', name, params || {});
      if (clarity) w.clarity('event', name);
    };
    (w.zyQ || []).forEach(function (e) { send(e[0], e[1]); });
    w.zyQ = [];
    w.zyTrack = send;
  }

  function clearCookies() {
    var host = location.hostname.replace(/^www\./, '');
    d.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (!/^(_ga|_gid|_gat|_clck|_clsk|CLID|MUID)/.test(name)) return;
      ['', ';domain=' + host, ';domain=.' + host].forEach(function (dom) {
        d.cookie = name + '=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/' + dom;
      });
    });
  }

  var banner = d.querySelector('[data-consent]');
  function show(on) { if (banner) banner.hidden = !on; }

  function choose(value) {
    var before = read();
    try { localStorage.setItem(KEY, value + ':' + Date.now()); } catch (e) { /* storage blocked */ }
    show(false);
    if (value === 'granted') { load(); return; }
    clearCookies();
    if (before === 'granted' && loaded) location.reload();   // unload the scripts already running
  }

  d.addEventListener('click', function (e) {
    var b = e.target.closest('[data-consent-choice]');
    if (b) { choose(b.getAttribute('data-consent-choice')); return; }
    if (e.target.closest('[data-consent-open]')) {
      show(true);
      var first = banner && banner.querySelector('button'); if (first) first.focus();
    }
  });

  var c = read();
  if (c === 'granted') load();
  else if (!c) show(true);
}());
