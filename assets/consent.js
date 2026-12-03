/* Google Analytics 4, loaded only after the visitor accepts analytics cookies (UK GDPR / PECR).
   Set GA_ID to the "G-XXXXXXX" measurement ID to switch analytics on. Empty = off, no banner. */
(function () {
  var GA_ID = 'G-DT20QPWKHL';
  var KEY = 'epa_cookie_choice';
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  /* Owner opt-out: visit any page with ?internal=on to stop this browser being counted in
     Google Analytics (stored on this device). ?internal=off turns counting back on. */
  var IKEY = 'epa_internal';
  try {
    var iq = new URLSearchParams(location.search).get('internal');
    if (iq === 'on') localStorage.setItem(IKEY, '1');
    if (iq === 'off') localStorage.removeItem(IKEY);
  } catch (e) {}
  function isInternal() { try { return localStorage.getItem(IKEY) === '1'; } catch (e) { return false; } }

  /* Send an event to GA4. Does nothing unless analytics was accepted and loaded. */
  window.epaTrack = function (name, params) {
    if (window.__gaLoaded && typeof window.gtag === 'function') window.gtag('event', name, params || {});
  };
  /* Track clicks on enquiry buttons (any link to the contact form) and email links. */
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[href]'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (h.indexOf('#contact') !== -1) {
      var q = new URLSearchParams((h.split('?')[1] || '').replace(/&amp;/g, '&'));
      window.epaTrack('cta_click', { cta_type: q.get('type') || 'call', cta_interest: q.get('interest') || '',
        cta_text: (a.textContent || '').trim().slice(0, 80) });
    } else if (h.indexOf('mailto:') === 0) {
      window.epaTrack('email_click', { link_text: (a.textContent || '').trim().slice(0, 80) });
    }
  }, true);

  function loadGA() {
    if (window.__gaLoaded || !GA_ID || isInternal()) return; window.__gaLoaded = true;
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID; document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date()); gtag('config', GA_ID, { anonymize_ip: true });
  }
  function banner() {
    if (document.getElementById('cc')) return;
    var d = document.createElement('div'); d.className = 'cc'; d.id = 'cc';
    d.setAttribute('role', 'region'); d.setAttribute('aria-label', 'Cookie choices');
    d.innerHTML = '<p><b>Can we use analytics cookies?</b> We use Google Analytics to see which pages help people most. ' +
      'Nothing is set unless you accept. <a href="/#legal-cookies">Cookie policy</a></p>' +
      '<div class="ctas"><button class="btn lem sm" type="button" data-c="yes">Accept analytics</button>' +
      '<button class="btn out sm" type="button" data-c="no">Reject</button></div>';
    d.addEventListener('click', function (e) {
      var c = e.target.getAttribute && e.target.getAttribute('data-c'); if (!c) return;
      set(c); d.remove(); if (c === 'yes') loadGA();
    });
    document.body.appendChild(d);
  }
  window.epaCookieSettings = function () { if (GA_ID) banner(); };
  if (!GA_ID) return;
  var c = get();
  if (c === 'yes') loadGA(); else if (c !== 'no') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', banner); else banner();
  }
})();
