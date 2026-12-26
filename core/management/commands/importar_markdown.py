"""Importa um artigo em Markdown para o Wagtail (Fase 11).

Uso:
    python manage.py importar_markdown <arquivo.md> --tipo post
    python manage.py importar_markdown <arquivo.md> --tipo projeto --projeto <slug>

Opções:
    --atualizar      substitui o corpo de um post ou projeto que já tem artigo
    --raiz <pasta>   pasta de onde partem as imagens com caminho absoluto (/assets/...).
                     Padrão: a primeira pasta acima do arquivo com _config.yml ou index.html
    --capa <arquivo> capa no lugar da indicada no cabeçalho
    --slug <slug>    slug do post (padrão: nome do arquivo sem a data do Jekyll)
    --resumo <texto> resumo, quando o cabeçalho do arquivo não tem
    --manter-resumo  num projeto que já existe, não troca o resumo atual
    --rascunho       salva sem publicar

Cabeçalho aceito: o do modelo do kit (titulo, resumo, categoria, ano, data, status,
stack, github, demo, capa, capa_alt; para criar um projeto novo, também problema
e abordagem) e o do Jekyll (title/name, description, date, categories, image).
"""
import datetime as dt
import re
from pathlib import Path
from urllib.parse import unquote

import frontmatter
from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand, CommandError
from django.utils import translation
from wagtail.images import get_image_model
from wagtail.models import Locale
from wagtail.utils.file import hash_filelike

from blog.models import BlogIndexPage, PostPage
from core.choices import PROJECT_CATEGORIES, PROJECT_STATUS
from core.markdown_import import convert, is_external
from core.models import PostCategory
from projects.models import ProjectCategory, ProjectIndexPage, ProjectPage

JEKYLL_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-(.+)$")


class Command(BaseCommand):
    help = "Importa um artigo em Markdown como post ou como artigo de um projeto."

    def add_arguments(self, parser):
        parser.add_argument("arquivo")
        parser.add_argument("--tipo", choices=["post", "projeto"], required=True)
        parser.add_argument("--projeto", help="slug do projeto (com --tipo projeto)")
        parser.add_argument("--atualizar", action="store_true")
        parser.add_argument("--raiz")
        parser.add_argument("--capa")
        parser.add_argument("--slug")
        parser.add_argument("--resumo")
        parser.add_argument("--manter-resumo", action="store_true")
        parser.add_argument("--rascunho", action="store_true")

    def handle(self, *args, **opts):
        self.path = Path(opts["arquivo"]).resolve()
        if not self.path.is_file():
            raise CommandError(f"Arquivo não encontrado: {self.path}")
        self.root = Path(opts["raiz"]).resolve() if opts["raiz"] else self.find_root()
        self.opts = opts
        self.images = {}
        self.locale = Locale.get_default()
        # Imagens criadas fora do admin (criar_estrutura) ficam sem hash, e sem
        # hash a busca por arquivo igual não as encontra. Calcula o que faltar.
        for image in get_image_model().objects.filter(file_hash=""):
            image.get_file_hash()

        post = frontmatter.load(self.path)
        self.meta = {k: v for k, v in post.metadata.items() if v not in (None, "")}
        blocks, warnings = convert(post.content, self.load_image)
        for w in dict.fromkeys(warnings):  # sem repetir, na ordem
            self.stdout.write(self.style.WARNING(f"  aviso: {w}"))

        with translation.override("pt-br"):  # rótulos das choices em português
            if opts["tipo"] == "post":
                page = self.import_post(blocks)
            else:
                if not opts["projeto"]:
                    raise CommandError("--tipo projeto precisa de --projeto <slug>")
                page = self.import_project(blocks)

        state = "rascunho" if opts["rascunho"] else "publicado"
        self.stdout.write(self.style.SUCCESS(
            f"{page.title}: {len(blocks)} blocos, {len(self.images)} imagens ({state}) → {page.url or page.slug}"
        ))

    # -------------------------------------------------------------- post

    def import_post(self, blocks):
        index = BlogIndexPage.objects.get(locale=self.locale)
        slug = self.opts["slug"] or self.slug_from_filename()
        page = PostPage.objects.child_of(index).filter(slug=slug).first()
        if page and not self.opts["atualizar"]:
            raise CommandError(f"O post {slug!r} já existe. Use --atualizar para substituir.")
        if page is None:
            page = PostPage(slug=slug)
        page.title = self.required("titulo", "title", "name")
        page.summary = self.summary(required=True)
        page.date = self.date()
        page.category = self.post_category()
        self.set_cover(page)
        page.body = blocks
        if page.pk is None:
            page.live = not self.opts["rascunho"]  # add_child salvaria a página já no ar
            index.add_child(instance=page)
        return self.save(page)

    def post_category(self):
        name = self.get("categoria")
        if name is None and isinstance(self.meta.get("categories"), list):
            name = self.meta["categories"][0]
        if not name:
            raise CommandError("Falta a categoria do post (categoria ou categories).")
        category = PostCategory.objects.filter(locale=self.locale, name=name).first()
        if category is None:
            category = PostCategory.objects.create(locale=self.locale, name=str(name))
            self.stdout.write(f"  categoria criada: {name}")
        return category

    # ----------------------------------------------------------- projeto

    def import_project(self, blocks):
        slug = self.opts["projeto"]
        page = ProjectPage.objects.filter(locale=self.locale, slug=slug).first()
        if page is None:
            return self.create_project(slug, blocks)
        if page.has_article and not self.opts["atualizar"]:
            raise CommandError(f"O projeto {slug!r} já tem artigo. Use --atualizar para substituir.")
        if not self.opts["manter_resumo"]:
            page.summary = self.summary(required=True)
        self.set_cover(page)
        page.body = blocks
        return self.save(page)

    def create_project(self, slug, blocks):
        """Projeto novo: o cabeçalho precisa trazer os campos do card e do modal."""
        index = ProjectIndexPage.objects.get(locale=self.locale)
        approach = self.required("abordagem")
        if isinstance(approach, list):
            approach = "\n".join(str(a) for a in approach)
        stack = self.required("stack")
        if isinstance(stack, list):
            stack = ", ".join(str(s) for s in stack)
        page = ProjectPage(
            slug=slug,
            title=self.required("titulo", "title", "name"),
            summary=self.summary(required=True),
            date=self.date(),
            status=self.choice("status", PROJECT_STATUS),
            stack=stack,
            problem=self.required("problema"),
            approach=approach,
            github_url=self.get("github") or "",
            demo_url=self.get("demo") or "",
            body=blocks,
        )
        page.category_items = [ProjectCategory(category=self.choice("categoria", PROJECT_CATEGORIES))]
        self.set_cover(page)
        page.live = not self.opts["rascunho"]  # add_child salvaria a página já no ar
        index.add_child(instance=page)
        self.stdout.write(f"  projeto criado: {slug}")
        return self.save(page)

    # ------------------------------------------------------- cabeçalho

    def get(self, *keys):
        for key in keys:
            if key in self.meta:
                return self.meta[key]
        return None

    def required(self, *keys):
        value = self.get(*keys)
        if value is None:
            raise CommandError(f"Falta no cabeçalho do arquivo: {' ou '.join(keys)}")
        return value

    def summary(self, required):
        value = self.opts["resumo"] or self.get("resumo", "description")
        if required and not value:
            raise CommandError("Falta o resumo (resumo/description no cabeçalho ou --resumo).")
        return " ".join(str(value).split())

    def choice(self, key, choices):
        """Aceita o slug ("concluido") ou o rótulo ("Concluído")."""
        raw = str(self.required(key)).strip()
        for slug, label in choices:
            if raw.lower() in (slug, str(label).lower()):
                return slug
        options = ", ".join(f"{slug} ({label})" for slug, label in choices)
        raise CommandError(f"{key} {raw!r} inválido. Opções: {options}")

    def date(self):
        value = self.get("data", "date")
        if isinstance(value, dt.datetime):
            return value.date()
        if isinstance(value, dt.date):
            return value
        if isinstance(value, str):
            return dt.date.fromisoformat(value[:10])
        m = JEKYLL_DATE_RE.match(self.path.stem)
        if m:
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
        year = self.get("ano")
        if year:
            self.stdout.write(self.style.WARNING(f"  aviso: sem data; usei 1º de janeiro de {year}"))
            return dt.date(int(year), 1, 1)
        raise CommandError("Falta a data (data, date, ano ou data no nome do arquivo).")

    def slug_from_filename(self):
        m = JEKYLL_DATE_RE.match(self.path.stem)
        return (m[4] if m else self.path.stem).lower()

    # ---------------------------------------------------------- imagens

    def find_root(self):
        for folder in self.path.parents:
            if (folder / "_config.yml").exists() or (folder / "index.html").exists():
                return folder
        return self.path.parent

    def set_cover(self, page):
        src = self.opts["capa"] or self.get("capa", "image")
        if not src:
            return
        image = None if is_external(str(src)) else self.load_image(str(src))
        if image is None:
            self.stdout.write(self.style.WARNING(f"  aviso: capa externa pulada: {src}"))
            return
        page.cover = image
        page.cover_alt = self.get("capa_alt") or ""

    def load_image(self, src):
        """Arquivo local → imagem do Wagtail. Arquivo igual já enviado é reaproveitado."""
        if is_external(src):
            return None
        clean = unquote(src.split("?")[0].split("#")[0])
        if clean.startswith("/"):
            candidates = [self.root / clean.lstrip("/")]
        else:
            candidates = [self.path.parent / clean, self.root / clean]
        path = next((p.resolve() for p in candidates if p.is_file()), None)
        if path is None:
            raise CommandError(f"Imagem não encontrada: {src} (procurei em {', '.join(map(str, candidates))})")
        if path in self.images:
            return self.images[path]
        Image = get_image_model()
        with path.open("rb") as f:
            file_hash = hash_filelike(f)
        image = Image.objects.filter(file_hash=file_hash).first()
        if image is None:
            with path.open("rb") as f:
                image = Image(title=path.name, file=ImageFile(f, name=path.name), file_hash=file_hash)
                image.save()
        self.images[path] = image
        return image

    # ------------------------------------------------------------ salvar

    def save(self, page):
        revision = page.save_revision()
        if not self.opts["rascunho"]:
            revision.publish()
        page.refresh_from_db()
        return page
