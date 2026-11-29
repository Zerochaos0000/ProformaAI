/* REProforma shareable results link.
   Copies a link that stores the numbers you entered AFTER the "#" in the URL. Browsers never send the part after "#"
   to any server, so nothing is uploaded. Opening such a link fills the form and runs the calculation.
   Usage (end of body):  <script src="share.js" data-tool="refinance" data-run="upd" data-exclude="dealName,dealAddress"></script> */
(function () {
  var me = document.currentScript;
  var TOOL = (me && me.getAttribute('data-tool')) || 'unknown';
  var RUN = (me && me.getAttribute('data-run')) || '';
  var EXCL = ((me && me.getAttribute('data-exclude')) || '').split(',').filter(Boolean);
  var PREFIX = '#in?';

  function ga(action, params) { try { if (window.gtag) window.gtag('event', action, params); } catch (e) {} }

  function fields() {
    var out = [], nodes = document.querySelectorAll('input[id],select[id],textarea[id]');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i], t = (el.type || '').toLowerCase();
      if (EXCL.indexOf(el.id) >= 0) continue;
      if (t === 'email' || t === 'password' || t === 'file' || t === 'button' || t === 'submit' || t === 'hidden') continue;
      if (el.closest && el.closest('.modal,[role="dialog"],.no-share')) continue;
      out.push(el);
    }
    return out;
  }

  function build() {
    var p = new URLSearchParams();
    fields().forEach(function (el) {
      if (el.type === 'checkbox' || el.type === 'radio') { if (el.checked) p.set(el.id, '1'); else p.set(el.id, '0'); }
      else if (String(el.value).trim() !== '') p.set(el.id, el.value);
    });
    return location.origin + location.pathname + location.search + PREFIX + p.toString();
  }

  function fire(el, type) { try { el.dispatchEvent(new Event(type, { bubbles: true })); } catch (e) {} }

  function restore(qs) {
    var p = new URLSearchParams(qs), touched = [];
    p.forEach(function (v, id) {
      var el = document.getElementById(id);
      if (!el || EXCL.indexOf(id) >= 0) return;
      var t = (el.type || '').toLowerCase();
      if (t === 'email' || t === 'password' || t === 'file') return;
      if (t === 'checkbox' || t === 'radio') el.checked = (v === '1');
      else if (el.tagName === 'SELECT') { var ok = false; for (var i = 0; i < el.options.length; i++) if (el.options[i].value === v) ok = true; if (ok) el.value = v; else return; }
      else el.value = v.slice(0, 200);
      touched.push(el);
    });
    var realAlert = window.alert; window.alert = function () {};
    window._gaMethod = 'shared';
    try {
      touched.forEach(function (el) { fire(el, 'input'); fire(el, 'change'); });
      if (RUN && typeof window[RUN] === 'function') window[RUN]();
    } catch (e) {} finally { window.alert = realAlert; }
    setTimeout(function () { window._gaMethod = 'manual'; }, 2600);
    return touched.length;
  }

  function note(msg) {
    var n = document.getElementById('shareNote');
    if (!n) return;
    n.textContent = msg; n.style.display = msg ? 'block' : 'none';
    clearTimeout(note._t); if (msg) note._t = setTimeout(function () { n.style.display = 'none'; }, 7000);
  }

  function copy() {
    var url = build(), btn = document.getElementById('shareBtn');
    function done() {
      ga('share_link_copied', { tool: TOOL });
      if (btn) { var o = btn.getAttribute('data-label') || btn.textContent; btn.setAttribute('data-label', o); btn.textContent = '✓ Link copied'; setTimeout(function () { btn.textContent = o; }, 2200); }
      note('Link copied. It contains the numbers you entered, so share it only with people you trust.');
    }
    function fallback() {
      var ta = document.createElement('textarea'); ta.value = url; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-9999px;top:0;';
      document.body.appendChild(ta); ta.select(); var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      if (ok) done(); else note('Could not copy automatically. Copy this link: ' + url);
    }
    if (navigator.clipboard && navigator.clipboard.writeText && window.isSecureContext) navigator.clipboard.writeText(url).then(done, fallback);
    else fallback();
    return url;
  }

  window.REPRO_SHARE = { build: build, copy: copy, restore: restore };

  function init() {
    // a note line the button writes into (kept out of print)
    var btn = document.getElementById('shareBtn');
    if (btn && !document.getElementById('shareNote')) {
      var n = document.createElement('div'); n.id = 'shareNote'; n.className = 'no-print'; n.setAttribute('role', 'status'); n.setAttribute('aria-live', 'polite');
      n.style.cssText = 'display:none;flex-basis:100%;font-size:12px;color:#166534;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;padding:7px 10px;max-width:520px;word-break:break-all;';
      btn.parentNode.appendChild(n);
    }
    if (location.hash.indexOf(PREFIX) === 0) {
      var qs = location.hash.slice(PREFIX.length), count = restore(qs);
      if (count) ga('share_link_opened', { tool: TOOL });
      try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
    }
  }
  if (document.readyState === 'complete') setTimeout(init, 30);
  else window.addEventListener('load', function () { setTimeout(init, 30); });
})();
