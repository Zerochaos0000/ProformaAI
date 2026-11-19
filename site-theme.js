/* REProforma shared theme toggle · site-theme.js
   The initial theme is set by a tiny inline script in each page's <head>
   (reads localStorage 'reproforma_theme', falls back to the OS setting).
   This file only wires up the toggle button. */
(function () {
  var b = document.getElementById('themeBtn');
  if (!b) return;
  function cur() { return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'; }
  function label() { b.setAttribute('aria-label', cur() === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'); }
  label();
  b.addEventListener('click', function () {
    var n = cur() === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', n);
    try { localStorage.setItem('reproforma_theme', n); } catch (e) {}
    label();
    try { if (typeof gtag === 'function') gtag('event', 'theme_toggle', { theme: n }); } catch (e) {}
  });
})();
