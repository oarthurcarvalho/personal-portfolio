# Kit de design — Portfólio Arthur Carvalho

Tudo o que você precisa para montar o site em Django ou Wagtail com o mesmo visual do protótipo.

```
kit-design-arthur-carvalho/
├── LEIA-ME.md                ← este guia
├── PROMPT-PLANEJAMENTO.md    ← prompt para o Claude planejar a construção e o cronograma
├── componentes/
│   └── componentes.html      ← guia visual: cada componente com o HTML pronto para copiar
├── tokens/
│   ├── tokens.json           ← cores, fontes, tamanhos, raios e medidas de layout
│   ├── tokens.css            ← os mesmos tokens como variáveis CSS
│   └── tailwind.config.js    ← configuração do Tailwind para o projeto Django
├── css/
│   ├── input.css             ← CSS de entrada do Tailwind (base + estilos do artigo)
│   └── highlight-theme.css   ← tema do realce de código (highlight.js)
├── assets/
│   ├── capas/                ← capas provisórias dos projetos (SVG)
│   ├── favicon/              ← favicon, ícones de app e site.webmanifest
│   └── icones/               ← ícones da interface e das skills (SVG)
├── referencia/               ← capturas das telas (desktop, celular, modal, artigo)
└── prototipo/                ← site estático completo (início, todos os projetos, blog, artigo, artigos .md)
```

Abra `componentes/componentes.html` no navegador para ver todos os componentes, inclusive as linhas de lista e a paginação.

---

## 1. Usando no Django

**Tailwind.** Instale o Tailwind CLI (standalone ou via npm) na raiz do projeto, copie `tokens/tailwind.config.js` e `css/input.css` e compile:

```bash
npx tailwindcss -i css/input.css -o static/css/site.css --watch    # desenvolvimento
npx tailwindcss -i css/input.css -o static/css/site.css --minify   # produção
```

Ajuste o `content` do `tailwind.config.js` para onde ficam seus templates. O protótipo usa o Tailwind por CDN só para facilitar o teste; em produção, use o CSS compilado.

**No `base.html`:**

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/devicon@2.18.0/devicon.min.css">
<link rel="stylesheet" href="{% static 'css/site.css' %}">
<link rel="stylesheet" href="{% static 'css/highlight-theme.css' %}">

<link rel="icon" href="{% static 'favicon/favicon.ico' %}" sizes="32x32">
<link rel="icon" href="{% static 'favicon/favicon.svg' %}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{% static 'favicon/apple-touch-icon.png' %}">
<link rel="manifest" href="{% static 'favicon/site.webmanifest' %}">
```

Se o `site.webmanifest` ficar dentro de `static/favicon/`, os caminhos dos ícones dentro dele continuam funcionando, porque são relativos ao próprio arquivo.

**Realce de código nos artigos:** carregue o highlight.js na página do artigo e chame `hljs.highlightAll()`, ou gere o HTML já colorido no servidor com Pygments.

---

## 2. Tokens

| Token | Valor | Uso | Tailwind |
|---|---|---|---|
| ink | `#161616` | fundo principal | `bg-ink` |
| panel | `#1E1E1E` | cards, campos, rodapé | `bg-panel` |
| raised | `#262626` | tags, chips, estado ativo | `bg-raised` |
| line | `#2E2E2E` | bordas | `border-line` |
| snow | `#F5F5F5` | títulos | `text-snow` |
| mist | `#A3A3A3` | parágrafos | `text-mist` |
| accent | `#F59E0B` | botão principal, destaques | `bg-accent` `text-accent` |
| accent-soft | `#FBBF24` | hover do botão principal | `hover:bg-accent-soft` |

**Fontes:** Plus Jakarta Sans (títulos, `font-display`), Inter (texto, `font-sans`), JetBrains Mono (código, `font-mono`).

**Escala de texto**

| Elemento | Tamanho | Classes |
|---|---|---|
| Título do hero | 60 px / 36 px no celular | `font-display text-4xl sm:text-5xl lg:text-[3.75rem] font-extrabold` |
| Título de seção | 36 px / 30 px | `font-display text-3xl md:text-4xl font-bold tracking-tight` |
| Título de card | 20 px | `font-display text-xl font-bold` |
| Texto | 16 px | `leading-relaxed` |
| Descrição de card | 14 px | `text-sm leading-relaxed` |
| Rótulo | 12 px, caixa alta | `text-xs font-semibold uppercase tracking-[0.14em] text-accent` |

**Raios:** botões 8 px (`rounded-lg`), campos, código e imagens 12 px (`rounded-xl`), cards 16 px (`rounded-2xl`), etiquetas e filtros em pílula (`rounded-full`).

**Layout:** largura máxima de 1216 px (`max-w-site`), margens laterais `px-5 md:px-10`, seções com `py-20 md:py-24`, cabeçalho de 80 px (`h-20`) e texto do artigo com até 768 px (`max-w-3xl`).

---

## 3. Componentes

Copie o HTML de `componentes/componentes.html`. Resumo das classes:

- **Botão primário:** `inline-flex h-12 items-center gap-2 rounded-lg bg-accent px-7 text-sm font-semibold text-ink hover:bg-accent-soft`
- **Botão secundário:** `inline-flex h-12 items-center rounded-lg border border-snow/30 px-7 text-sm font-semibold text-snow hover:border-accent hover:text-accent`
- **Botão compacto** (modal, artigo): troque `h-12 px-7` por `h-11 px-5`
- **Etiqueta de categoria:** `rounded-full bg-accent/15 px-3 py-1 text-xs font-semibold text-accent`
- **Tag de stack:** `rounded-full bg-raised px-3 py-1 text-xs font-medium text-snow`
- **Card:** `rounded-2xl border border-line bg-panel p-7`
- **Campo:** `h-12 w-full rounded-xl border border-line bg-panel px-4 text-snow placeholder:text-mist focus:border-accent focus:outline-none`
- **Filtro:** `h-10 rounded-full bg-panel px-5 text-sm font-semibold text-mist aria-selected:bg-accent aria-selected:text-ink`
- **Seletor de idioma:** grupo com `rounded-lg border border-line p-1`; botões com `aria-pressed:bg-raised aria-pressed:text-snow`

**Conteúdo do artigo:** envolva o texto renderizado em `<div class="artigo">…</div>`. Os estilos de títulos, listas, imagens com legenda, tabelas, citações e blocos de código já estão em `css/input.css`. No Wagtail, cada bloco do StreamField gera esse mesmo HTML:

| Bloco | HTML gerado |
|---|---|
| Código | `<div class="code-block"><div class="code-head">…</div><pre><code class="hljs language-python">…</code></pre></div>` |
| Imagem | `<figure><img src="…" style="width:70%"><figcaption>Legenda</figcaption></figure>` |
| Destaque | `<blockquote><p>…</p></blockquote>` |

---

## 4. Páginas e regras de listagem

| Página | Arquivo no protótipo | Regra |
|---|---|---|
| Início | `index.html` | Projetos do mais recente para o mais antigo, **no máximo 6** por filtro (Todos, Machine Learning, Análise de Dados, Engenharia de Dados). Blog com os **3 posts mais recentes**. |
| Todos os projetos | `projetos.html` | Lista completa, do mais recente para o mais antigo, **5 por página** (`?pagina=2`). |
| Todos os posts | `blog.html` | Mesma regra: 5 por página. |
| Artigo | `artigo.html?p=<slug>` | Lê `artigos/<slug>.md`. No Wagtail vira a página do post. |

Os botões **Ver todos os projetos** e **Ver todos os posts** ficam centralizados embaixo de cada seção da página inicial.

No Django, cada projeto e cada post precisa de um campo de **data**, que define a ordem. No protótipo, as datas são provisórias.

```python
# views.py (Django puro); no Wagtail, a mesma lógica vai no get_context da página
from django.core.paginator import Paginator

def projetos(request):
    qs = Projeto.objects.order_by("-data")
    pagina = Paginator(qs, 5).get_page(request.GET.get("pagina"))
    return render(request, "projetos.html", {"pagina": pagina})

def inicio(request):
    filtro = request.GET.get("categoria")
    qs = Projeto.objects.order_by("-data")
    if filtro:
        qs = qs.filter(categorias__slug=filtro)
    return render(request, "index.html", {"projetos": qs[:6], "posts": Post.objects.order_by("-data")[:3]})
```

---

## 5. Ícones e logos

- **Interface:** `assets/icones/*.svg`, com traço de 2 px no estilo Lucide. Eles usam `currentColor`, então pegam a cor do texto (`text-snow`, `text-accent`). Botões só com ícone precisam de `aria-label`.
- **Skills:** logos do Devicon (CDN, licença MIT), sempre em branco: `<i class="devicon-python-plain text-[26px] text-snow" aria-hidden="true"></i>`. SQL usa o ícone `skill-db.svg`, porque não tem logo oficial.

---

## 6. Imagens dos projetos

As capas são ilustrações cartoon com fundo escuro (`#1C1C1C`), tons de cinza quente e âmbar como única cor de destaque. Gere em **1600 × 900** e salve em **WebP**. Os cards cortam um pouco das laterais (proporção 16:10), então mantenha o desenho centralizado.

Estilo base para os prompts:

```
Flat cartoon illustration, clean vector style, bold rounded outlines, soft cel shading.
Dark charcoal background (#1C1C1C) with subtle grain, no gradient.
Limited palette: warm grays, off-white highlights (#F5F5F5) and amber (#F59E0B) as the only accent color.
One clear subject in the center with generous empty space around it, friendly and calm mood.
Wide 16:9 composition. No text, no letters, no logos, no watermark.
```

Use a primeira capa aprovada como referência de estilo para gerar as próximas.
