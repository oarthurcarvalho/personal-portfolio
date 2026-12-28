# arthurcarvalho.me

Código do meu portfólio de Ciência de Dados: projetos, artigos e contato, em português e inglês.

O site é escrito num CMS (Django + Wagtail) que roda só no meu computador. Um comando exporta as páginas publicadas para HTML estático, e esse HTML vai para o GitHub Pages. Não há servidor em produção: nada de banco, formulário com POST ou sessão no site no ar.

```
admin do Wagtail (local)  →  exportar_site  →  build/ (HTML estático)  →  GitHub Pages
```

O conteúdo (textos, imagens, currículos) fica no banco `db.sqlite3` e na pasta `media/`, que **não** entram no Git. O repositório guarda só o código, os templates e o design.

## Stack

| Parte | Ferramenta |
|---|---|
| CMS | Django 5.2, Wagtail 8.1 |
| Tradução | wagtail-localize 1.15 (páginas) e gettext (interface) |
| CSS | Tailwind CSS 3.4, binário standalone (sem Node) |
| Markdown antigo | markdown-it-py, mdit-py-plugins, python-frontmatter |
| Formulário de contato | Web3Forms, chamado pelo JavaScript |
| Publicação | ghp-import no branch `gh-pages` |

## Estrutura

| Pasta | O que tem |
|---|---|
| `config/` | settings (`base.py`, `dev.py`), URLs com prefixo de idioma, redirecionamentos de URLs antigas |
| `core/` | modelos base, blocos dos artigos, configurações do site, template tags, comandos e testes |
| `home/`, `projects/`, `blog/` | página inicial, projetos e posts |
| `templates/` | templates do Django; `includes/` e `blocks/` são as partes reaproveitadas |
| `assets/css/input.css` | entrada do Tailwind; a saída vai para `static/css/site.css` (fora do Git) |
| `static/` | JS, fontes, favicons e o CSS gerado |
| `locale/` | traduções da interface (`.po`; o `.mo` é gerado e fica fora do Git) |
| `design/kit/` | kit de design: protótipo em HTML, tokens, capas e telas de referência |
| `scripts/` | `baixar_tailwind.sh` |

## Setup

Precisa de Python 3.12, GNU gettext e `curl`.

```bash
git clone git@github.com:oarthurcarvalho/personal-portfolio.git
cd personal-portfolio

# Python e dependências
python3.12 -m venv .venv            # com pyenv, o .python-version já escolhe a versão
source .venv/bin/activate
pip install -r requirements.txt

# gettext (para compilar as traduções da interface)
sudo apt install gettext            # macOS: brew install gettext

# Variáveis de ambiente
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
# cole o valor em DJANGO_SECRET_KEY no .env

# Tailwind 3.4 em bin/tailwindcss
./scripts/baixar_tailwind.sh

# Banco
python manage.py migrate
python manage.py createsuperuser
```

Depois, escolha uma das opções:

- **Conteúdo de exemplo:** `python manage.py criar_estrutura` cria os idiomas, o site, a home, as duas listas e o conteúdo do protótipo. Com `--sem-conteudo`, cria só a estrutura. Serve para mexer no código, mas a exportação falha: alguns redirecionamentos de URLs antigas apontam para páginas que só existem no meu conteúdo (veja [URLs do site antigo](#urls-do-site-antigo)).
- **Meu conteúdo:** restaure um backup (veja [Backup](#backup)).

Por fim:

```bash
make test     # compila as traduções e roda os testes
make dev      # Tailwind em watch + runserver
```

O site abre em http://localhost:8000/ e o admin, em http://localhost:8000/admin/.

### Variáveis do `.env`

| Variável | Para quê |
|---|---|
| `DJANGO_SECRET_KEY` | chave do Django |
| `DEEPL_AUTH_KEY` | tradução automática no wagtail-localize (a chave do plano grátis termina em `:fx`) |
| `BACKUP_DIR` | pasta de destino do backup do conteúdo |

A chave do Web3Forms, o e-mail, os links e os currículos ficam no admin, em *Configurações → Configurações do site*.

## Rotina do dia a dia

**Escrever e publicar um post**

1. `make dev` e abra http://localhost:8000/admin/.
2. *Páginas → Todos os posts → Adicionar página filha → Post*. Preencha título, resumo, data, categoria e capa, monte o corpo com os blocos e confira na prévia.
3. **Publicar** (na setinha ao lado de "Salvar rascunho").
4. *Traduzir* → inglês → **Machine translate** → revise → **Publicar**.
5. Publique o site (veja [Publicação](#publicação)).

**Novo projeto:** o mesmo caminho, em *Todos os projetos*. Preencha também categorias, status, stack, "O problema", "Abordagem" (um item por linha) e os links. Ele aparece sozinho na home se estiver entre os mais recentes da categoria.

**Editar uma página em português que já tem tradução:** depois de publicar, use **Sync translated pages** e revise a versão em inglês.

**Importar um Markdown antigo:**

```bash
python manage.py importar_markdown caminho/post.md --tipo post --raiz pasta-do-site-antigo
python manage.py importar_markdown caminho/projeto.md --tipo projeto --projeto slug --atualizar
```

O front matter pode vir no formato do kit ou do Jekyll (`title`, `description`, `date`, `categories`, `image`). Outras opções: `--capa`, `--slug`, `--resumo`, `--manter-resumo` e `--rascunho`.

## Comandos

| Comando | Para quê |
|---|---|
| `make dev` | Tailwind em watch + `runserver` (outra porta: `make dev PORTA=8001`) |
| `make css` | CSS minificado |
| `make test` | compila as traduções e roda os testes |
| `make traducoes` | atualiza o `.po` com os textos novos da interface |
| `make mensagens` | compila o `.po` em `.mo` |
| `make exportar` | CSS, traduções e exportação para `build/` |
| `python manage.py criar_estrutura` | monta a árvore de páginas e o conteúdo inicial |
| `python manage.py importar_markdown arq.md --tipo post` | importa um Markdown antigo |
| `python manage.py exportar_site --saida build` | gera o site estático |
| `python -m http.server -d build 8001` | confere o site exportado antes de publicar |

A exportação falha se alguma página responder com erro, se faltar uma mídia citada ou se um link interno apontar para uma página que não foi gerada.

## Publicação

[PREENCHER na Fase 7: o `publicar.sh` (CSS, testes, exportação, backup e envio para o branch `gh-pages`), o domínio e a configuração do GitHub Pages.]

O site no ar só muda depois da publicação: publicar uma página no admin não basta.

## Backup

[PREENCHER na Fase 7: o comando `backup_conteudo` e o `BACKUP_DIR`.]

**Restaurar em outro computador:** siga o [Setup](#setup) até o `baixar_tailwind.sh`, sem o `migrate` e o `createsuperuser`. Copie o `db.sqlite3` para a raiz do projeto e coloque os arquivos de mídia em `media/`. Depois rode `python manage.py migrate` (só aplica o que faltar) e `make dev`.

## URLs do site antigo

As URLs do site em Jekyll (`/projects.html`, `/projects/0-brawl-stars.html`, `/about/` e outras) continuam funcionando. Elas estão em `OLD_URL_REDIRECTS`, em `config/settings/base.py`. A exportação gera, para cada uma, uma página que redireciona para a página nova.
