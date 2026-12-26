/* Página inicial: filtro de projetos, modal do case e formulário de contato.
   Portado do protótipo (design/kit/prototipo/index.html). Os dados dos projetos
   vêm do JSON "projects-data" e os textos, do JSON "i18n", ambos gerados pelo Django. */
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const T = JSON.parse($('#i18n').textContent);
  const PROJECTS = JSON.parse($('#projects-data').textContent);

  const ICON_EXT = '<svg aria-hidden="true" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>';
  const ICON_ARROW = '<svg aria-hidden="true" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M12 5l7 7-7 7"/></svg>';

  /* ---------- filtro de projetos ---------- */
  const tabs = $$('[data-filter]');
  const cards = $$('[data-project-card]');
  const MAX_HOME = 6; // projetos exibidos por filtro
  function applyFilter(filter) {
    tabs.forEach((t) => t.setAttribute('aria-selected', String(t.dataset.filter === filter)));
    let visible = 0;
    cards.forEach((c) => {
      const match = filter === 'todos' || c.dataset.category.split(' ').includes(filter);
      const show = match && visible < MAX_HOME; // os cards já vêm do mais recente para o mais antigo
      c.classList.toggle('hidden', !show);
      if (show) visible++;
    });
    $('#empty-state').classList.toggle('hidden', visible > 0);
  }
  applyFilter('todos');
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => applyFilter(t.dataset.filter));
    t.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const next = tabs[(i + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length];
      next.focus();
      applyFilter(next.dataset.filter);
    });
  });

  /* ---------- modal ---------- */
  const modal = $('#modal');
  const links = $('#modal-links');
  let lastFocus = null;
  const linkBtn = (href, label, primary) =>
    `<a href="${esc(href)}" target="_blank" rel="noopener" class="inline-flex h-11 items-center gap-2 rounded-lg px-5 text-sm font-semibold transition-colors ${primary ? 'bg-accent text-ink hover:bg-accent-soft' : 'border border-line text-snow hover:border-accent hover:text-accent'}">${esc(label)}
      ${ICON_EXT}</a>`;
  const articleBtn = (url) =>
    `<a href="${esc(url)}" class="inline-flex h-11 items-center gap-2 rounded-lg border border-line px-5 text-sm font-semibold text-snow transition-colors hover:border-accent hover:text-accent">${esc(T.readArticle)}
      ${ICON_ARROW}</a>`;
  const pending = (label) =>
    `<span class="inline-flex h-11 items-center rounded-lg border border-dashed border-line px-5 text-sm font-medium">${esc(label)}</span>`;

  function openModal(id, trigger) {
    const p = PROJECTS[id];
    if (!p) return;
    lastFocus = trigger || document.activeElement;
    $('#modal-title').textContent = p.title;
    $('#modal-cat').textContent = p.cat;
    $('#modal-year').textContent = p.year;
    $('#modal-status').textContent = p.status;
    $('#modal-problem').textContent = p.problem;
    $('#modal-approach').innerHTML = p.approach
      .map((a) => `<li class="flex gap-3"><span class="mt-2.5 h-1.5 w-1.5 shrink-0 rounded-full bg-accent"></span><span>${esc(a)}</span></li>`).join('');
    $('#modal-stack').innerHTML = p.stack
      .map((s) => `<li class="rounded-full bg-raised px-3 py-1.5">${esc(s)}</li>`).join('');
    links.innerHTML =
      (p.repo ? linkBtn(p.repo, T.viewOnGithub, true) : linkBtn(links.dataset.github, T.githubProfile, true)) +
      (p.article ? articleBtn(p.article) : pending(T.articleSoon)) +
      (p.demo ? linkBtn(p.demo, T.demo, false) : '');
    // A capa do modal é uma cópia do <img> do card
    const cover = $(`[data-project-card="${CSS.escape(id)}"] img`);
    $('#modal-cover').replaceChildren(cover ? cover.cloneNode(true) : '');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    document.body.classList.add('modal-open');
    $('#modal-close').focus();
  }
  function closeModal() {
    modal.classList.add('hidden');
    modal.classList.remove('flex');
    document.body.classList.remove('modal-open');
    if (lastFocus) lastFocus.focus();
  }
  $$('[data-open]').forEach((b) => b.addEventListener('click', () => openModal(b.dataset.open, b)));
  $('#modal-close').addEventListener('click', closeModal);
  $('[data-close]', modal).addEventListener('click', closeModal);
  document.addEventListener('keydown', (e) => {
    if (modal.classList.contains('hidden')) return;
    if (e.key === 'Escape') closeModal();
    if (e.key === 'Tab') { // foco preso dentro do modal
      const f = $$('a[href], button', modal).filter((el) => el.offsetParent !== null);
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });

  /* ---------- formulário de contato ----------
     Com a chave do Web3Forms no HTML (campo access_key), envia pela API deles.
     Sem a chave, abre o app de e-mail (mailto), como no protótipo. */
  const WEB3FORMS_URL = 'https://api.web3forms.com/submit';
  const form = $('#contact-form');
  const statusEl = $('#form-status');
  const submitBtn = $('button[type="submit"]', form);
  function setStatus(msg, ok) {
    statusEl.textContent = msg;
    statusEl.className = 'min-h-5 text-sm ' + (ok ? 'text-accent' : 'text-red-300');
  }
  async function sendWeb3Forms(data) {
    // Assunto preenchido vira o assunto do e-mail; vazio, fica o padrão do campo oculto.
    if (data.assunto.trim()) data.subject = data.assunto.trim();
    // A documentação do Web3Forms pede JSON nas chamadas por JavaScript.
    const res = await fetch(WEB3FORMS_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(data),
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok || !json.success) throw new Error(json.message || res.status);
  }
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email || '');
    $('#nome').setAttribute('aria-invalid', String(!data.nome.trim()));
    $('#email').setAttribute('aria-invalid', String(!emailOk));
    $('#mensagem').setAttribute('aria-invalid', String(!data.mensagem.trim()));
    if (!data.nome.trim() || !data.mensagem.trim() || !emailOk) {
      setStatus(T.formInvalid, false);
      return;
    }
    if (data.access_key) {
      submitBtn.disabled = true;
      try {
        await sendWeb3Forms(data);
        form.reset();
        setStatus(T.formSent, true);
      } catch {
        setStatus(T.formError, false);
      } finally {
        submitBtn.disabled = false;
      }
      return;
    }
    if (!form.dataset.email) {
      setStatus(T.formError, false);
      return;
    }
    const subject = encodeURIComponent(data.assunto.trim() || `${T.formSubjectPrefix} — ${data.nome}`);
    const body = encodeURIComponent(`${data.mensagem}\n\n${data.nome} · ${data.email}${data.empresa ? ' · ' + data.empresa : ''}`);
    window.location.href = `mailto:${form.dataset.email}?subject=${subject}&body=${body}`;
    setStatus(T.formOpeningMail, true);
  });
})();
