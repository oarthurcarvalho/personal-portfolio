"""Monta a árvore de páginas do site e carrega o conteúdo inicial do protótipo.

Uso:
    python manage.py criar_estrutura                 # estrutura + 6 projetos e 3 posts
    python manage.py criar_estrutura --sem-conteudo  # só idiomas, site, home e as duas listas

Idempotente: o que já existe (pelo slug) é mantido como está, sem sobrescrever
edições feitas no admin. Rodar de novo só cria o que falta.
"""

from pathlib import Path

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from wagtail.images import get_image_model
from wagtail.models import Locale, Page, Site

from blog.models import BlogIndexPage, PostPage
from core import seed_data as seed
from core.models import PostCategory
from home.models import HomePage
from projects.models import ProjectCategory, ProjectIndexPage, ProjectPage

COVERS_DIR = Path(settings.BASE_DIR) / "design" / "kit" / "assets" / "capas"
SITE_HOSTNAME = "arthurcarvalho.me"


class Command(BaseCommand):
    help = "Cria a árvore de páginas e o conteúdo inicial do protótipo (idempotente)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sem-conteudo",
            action="store_true",
            help="Cria só a estrutura: idiomas, site, página inicial e as duas listas.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        self.created, self.kept = [], []

        pt = Locale.objects.get_or_create(language_code="pt-br")[0]
        Locale.objects.get_or_create(language_code="en")

        home = self.ensure_home(pt)
        self.ensure_site(home)
        self.remove_welcome_page()
        projects_index = self.ensure_index(home, ProjectIndexPage, seed.PROJECT_INDEX, pt)
        blog_index = self.ensure_index(home, BlogIndexPage, seed.BLOG_INDEX, pt)

        if not options["sem_conteudo"]:
            categories = {
                name: PostCategory.objects.get_or_create(name=name, locale=pt)[0]
                for name in seed.POST_CATEGORIES
            }
            for data in seed.PROJECTS:
                self.ensure_project(projects_index, data, pt)
            for data in seed.POSTS:
                self.ensure_post(blog_index, data, categories[data["category"]], pt)

        for label in self.created:
            self.stdout.write(f"  + {label}")
        self.stdout.write(self.style.SUCCESS(
            f"Pronto: {len(self.created)} criado(s), {len(self.kept)} já existia(m)."
        ))

    # ------------------------------------------------------------ páginas base

    def ensure_home(self, locale):
        home = HomePage.objects.filter(depth=2, locale=locale).first()
        if home:
            self.kept.append("Início")
            return home
        data = seed.HOME
        home = HomePage(
            title=data["title"], slug=data["slug"], locale=locale,
            hero_title=data["hero_title"], hero_highlight=data["hero_highlight"],
            hero_bio=data["hero_bio"], about_intro=data["about_intro"],
            about_steps=[("step", step) for step in data["about_steps"]],
            skills_intro=data["skills_intro"],
            skills=[("group", group) for group in data["skills"]],
            projects_intro=data["projects_intro"], blog_intro=data["blog_intro"],
            contact_intro=data["contact_intro"],
        )
        return self.publish(Page.get_first_root_node(), home)

    def ensure_site(self, home):
        """Um único Site, padrão, em https://arthurcarvalho.me.

        Sitemap e Open Graph saem com o domínio certo, e o admin local continua
        funcionando porque o site padrão atende qualquer host.
        """
        site = Site.objects.filter(is_default_site=True).first() or Site()
        site.hostname = SITE_HOSTNAME
        site.port = 443
        site.site_name = "Arthur Carvalho"
        site.root_page = home
        site.is_default_site = True
        site.save()
        Site.objects.exclude(pk=site.pk).delete()

    def remove_welcome_page(self):
        """Apaga a página "Welcome to your new Wagtail site!" criada pelo Wagtail."""
        page_type = ContentType.objects.get_for_model(Page)
        for page in Page.objects.filter(depth=2, content_type=page_type):
            page.delete()
            self.created.append(f"(apagada) {page.title}")

    def ensure_index(self, home, model, data, locale):
        index = model.objects.child_of(home).filter(slug=data["slug"]).first()
        if index:
            self.kept.append(data["title"])
            return index
        index = model(title=data["title"], slug=data["slug"], intro=data["intro"], locale=locale)
        return self.publish(home, index)

    # ------------------------------------------------------------ conteúdo

    def ensure_project(self, index, data, locale):
        if ProjectPage.objects.child_of(index).filter(slug=data["slug"]).exists():
            self.kept.append(data["title"])
            return
        page = ProjectPage(
            title=data["title"], slug=data["slug"], locale=locale,
            summary=data["summary"], date=data["date"], status=data["status"],
            stack=data["stack"], problem=data["problem"], approach="\n".join(data["approach"]),
            github_url=data["github_url"], demo_url=data["demo_url"],
            cover=self.cover(data["slug"]), cover_alt="",
        )
        page.category_items = [
            ProjectCategory(category=slug, sort_order=i)
            for i, slug in enumerate(data["categories"])
        ]
        self.publish(index, page)

    def ensure_post(self, index, data, category, locale):
        if PostPage.objects.child_of(index).filter(slug=data["slug"]).exists():
            self.kept.append(data["title"])
            return
        page = PostPage(
            title=data["title"], slug=data["slug"], locale=locale,
            summary=data["summary"], date=data["date"], category=category,
        )
        self.publish(index, page)

    def cover(self, slug):
        """Importa design/kit/assets/capas/<slug>.svg como imagem do Wagtail (uma vez só)."""
        Image = get_image_model()
        image = Image.objects.filter(title=slug).first()
        if image:
            return image
        path = COVERS_DIR / f"{slug}.svg"
        with path.open("rb") as f:
            image = Image(title=slug, file=File(f, name=path.name))
            image.save()
        self.created.append(f"imagem {path.name}")
        return image

    def publish(self, parent, page):
        parent.add_child(instance=page)
        page.save_revision().publish()
        self.created.append(f"{page._meta.verbose_name}: {page.title}")
        return page
