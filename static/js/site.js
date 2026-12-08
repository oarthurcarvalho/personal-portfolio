/* Comportamento comum a todas as páginas: menu mobile e link ativo no header.
   Portado do protótipo (design/kit/prototipo/index.html). Os textos vêm do
   JSON "i18n" que o base.html gera com os textos já traduzidos. */
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const T = JSON.parse(document.getElementById('i18n').textContent);

  /* ---------- menu mobile ---------- */
  const menuBtn = $('#menu-btn');
  const menu = $('#menu-mobile');
  if (menuBtn && menu) {
    const setMenu = (open) => {
      menu.classList.toggle('hidden', !open);
      menuBtn.setAttribute('aria-expanded', String(open));
      menuBtn.setAttribute('aria-label', open ? T.closeMenu : T.openMenu);
      $('#icon-open').classList.toggle('hidden', open);
      $('#icon-close').classList.toggle('hidden', !open);
    };
    menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
    $$('a', menu).forEach((a) => a.addEventListener('click', () => setMenu(false)));
    window.matchMedia('(min-width: 768px)').addEventListener('change', (e) => e.matches && setMenu(false));
  }

  /* ---------- link ativo no header ----------
     Só na página inicial, onde as seções existem. Os links são "/#sobre",
     então a comparação usa a.hash em vez do href inteiro. */
  const sections = ['sobre', 'skills', 'projetos', 'blog', 'contato']
    .map((id) => document.getElementById(id))
    .filter(Boolean);
  const navLinks = $$('[data-nav]');
  if (sections.length && navLinks.length) {
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        navLinks.forEach((a) => (a.dataset.active = String(a.hash === '#' + en.target.id)));
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    sections.forEach((s) => spy.observe(s));
  }
})();
