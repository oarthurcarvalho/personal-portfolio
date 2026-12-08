/* Páginas de artigo: realce de código, botão copiar, âncoras nos títulos e
   links externos em nova aba. Carregado depois do highlight.js (os dois com defer,
   então a ordem é mantida). Portado do protótipo (design/kit/prototipo/artigo.html). */
(() => {
  const T = JSON.parse(document.getElementById('i18n').textContent);

  if (window.hljs) window.hljs.highlightAll();

  /* ---------- botão copiar ---------- */
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-copy]');
    if (!b) return;
    const code = b.closest('.code-block').querySelector('code').innerText;
    try { await navigator.clipboard.writeText(code); } catch { return; }
    const label = b.querySelector('span');
    label.textContent = T.copied;
    setTimeout(() => (label.textContent = T.copy), 1600);
  });

  /* ---------- títulos com id e links externos ---------- */
  const slugify = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9\s-]/g, '').trim().replace(/\s+/g, '-');
  const corpo = document.querySelector('.artigo');
  if (corpo) {
    corpo.querySelectorAll('h2, h3').forEach((h) => { if (!h.id) h.id = slugify(h.textContent); });
    corpo.querySelectorAll('a[href^="http"]').forEach((a) => { a.target = '_blank'; a.rel = 'noopener'; });
  }

  /* ---------- rolagem até a âncora da URL ---------- */
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
})();
