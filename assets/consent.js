/* Google Analytics 4, loaded only after the visitor accepts analytics cookies (UK GDPR / PECR).
   Set GA_ID to the "G-XXXXXXX" measurement ID to switch analytics on. Empty = off, no banner. */
(function () {
  var GA_ID = 'G-DT20QPWKHL';
  var KEY = 'epa_cookie_choice';
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function loadGA() {
    if (window.__gaLoaded || !GA_ID) return; window.__gaLoaded = true;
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
