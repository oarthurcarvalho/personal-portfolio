"""Regras de negócio do site, conferidas antes de cada publicação.

Rodar com: python manage.py test

O conteúdo vem do criar_estrutura (6 projetos e 3 posts do protótipo). Cada
teste acrescenta o que precisa e tudo é desfeito ao fim dele. As imagens vão
para uma pasta temporária, nunca para o media/ de verdade.
"""
import datetime as dt
import json
import re
import shutil
import tempfile
from html import unescape
from io import BytesIO, StringIO
from pathlib import Path

from django.conf import settings
from django.core.files.images import ImageFile
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from PIL import Image as PILImage
from wagtail.images import get_image_model
from wagtail.models import Locale, Page
from wagtail_localize.models import StringSegment, TranslationSource
from wagtail_localize.operations import TranslationCreator

from blog.models import BlogIndexPage, PostPage
from core.choices import PROJECT_CATEGORIES
from core.models import PostCategory, SiteSettings
from home.models import HOME_LATEST_POSTS, HOME_PROJECTS_PER_FILTER, HomePage
from projects.models import ProjectCategory, ProjectIndexPage, ProjectPage

MEDIA_TMP = tempfile.mkdtemp(prefix="portfolio-test-media-")
SITE_URL = "https://arthurcarvalho.me"
KIT_ARTICLES = Path(settings.BASE_DIR) / "design/kit/prototipo/artigos"
# Os redirecionamentos de verdade apontam para páginas importadas na Fase 11,
# que não existem no banco de teste. Este mapa usa páginas do criar_estrutura.
TEST_REDIRECTS = {
    "/projects.html": "/projetos/",
    "/projects/0-brawl-stars.html": "/projetos/brawl/",
    "/about/": "/#sobre",
}


def tearDownModule():
    shutil.rmtree(MEDIA_TMP, ignore_errors=True)


def make_jpeg(title):
    """Imagem JPEG de verdade (as capas do seed são SVG)."""
    buf = BytesIO()
    PILImage.new("RGB", (1600, 900), (230, 160, 40)).save(buf, "JPEG")
    return get_image_model().objects.create(title=title, file=ImageFile(buf, name=f"{title}.jpg"))


def meta(html, name, attr="property"):
    """content da <meta property|name="..."> ou None."""
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)">', html)
    return unescape(m.group(1)) if m else None


def json_ld(html):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1)) if m else None


@override_settings(MEDIA_ROOT=MEDIA_TMP, OLD_URL_REDIRECTS=TEST_REDIRECTS)
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("criar_estrutura", stdout=StringIO())
        cls.home = HomePage.objects.get(locale__language_code="pt-br")
        cls.projects_index = ProjectIndexPage.objects.get()
        cls.blog_index = BlogIndexPage.objects.get()
        cls.cover = get_image_model().objects.first()

    # ------------------------------------------------------------ ajudantes

    def add_project(self, slug, date, categories, body=()):
        page = ProjectPage(
            title=f"Projeto {slug}", slug=slug, summary="Resumo.", date=date,
            status="concluido", stack="Python", problem="Problema.", approach="a\nb",
            cover=self.cover, body=list(body),
        )
        page.category_items = [
            ProjectCategory(category=c, sort_order=i) for i, c in enumerate(categories)
        ]
        self.projects_index.add_child(instance=page)
        page.save_revision().publish()
        return page

    def add_post(self, slug, date):
        page = PostPage(
            title=f"Post {slug}", slug=slug, summary="Resumo.", date=date,
            category=PostCategory.objects.first(), cover=self.cover,
        )
        self.blog_index.add_child(instance=page)
        page.save_revision().publish()
        return page

    def set_body(self, page, body):
        page.body = body
        page.save_revision().publish()
        return ProjectPage.objects.get(pk=page.pk)

    def translate_home(self):
        """Publica a home em inglês, como o wagtail-localize faria na Fase 8."""
        en = self.home.copy_for_translation(Locale.objects.get(language_code="en"))
        en.save_revision().publish()
        return en

    def translate_site(self):
        """Traduz a árvore inteira como o botão Traduzir do admin (sem DeepL).

        A lista de projetos em inglês passa a ter o slug "projects", como pede o guia.
        O wagtail-localize só publica no commit da transação (on_commit), que
        nunca acontece dentro de um TestCase. O captureOnCommitCallbacks executa
        a publicação página por página, como no admin. Acumulando tudo para o fim,
        a home seria publicada com uma cópia antiga, sem os filhos.
        """
        creator = TranslationCreator(user=None, target_locales=[Locale.objects.get(language_code="en")])
        for page in Page.objects.descendant_of(self.home, inclusive=True).order_by("path").specific():
            with self.captureOnCommitCallbacks(execute=True):
                creator.create_translations(page)
        index = ProjectIndexPage.objects.get(locale__language_code="en")
        index.slug = "projects"
        index.save_revision().publish()

    # ------------------------------------------------------------ testes

    def test_home_lists(self):
        # Além dos 6 do protótipo: um projeto de ML mais novo que todos e cinco
        # mais antigos, para ML passar de 6 e o corte por filtro aparecer.
        self.add_project("ml-novo", dt.date(2027, 1, 1), ["ml"])
        for i in range(5):
            self.add_project(f"ml-antigo-{i}", dt.date(2020, 1, i + 1), ["ml"])
        self.add_post("post-novo", dt.date(2027, 1, 1))

        resp = self.client.get("/")
        home_projects = resp.context["home_projects"]

        dates = [p.date for p in home_projects]
        self.assertEqual(dates, sorted(dates, reverse=True), "home_projects fora de ordem")

        # O JS mostra, em cada filtro, os primeiros 6 cards que combinam.
        # Eles têm de ser os 6 mais recentes daquele filtro.
        everything = ProjectPage.objects.live().order_by("-date", "-pk")
        filters = {"todos": everything}
        for slug, _label in PROJECT_CATEGORIES:
            filters[slug] = everything.filter(category_items__category=slug).distinct()
        for slug, queryset in filters.items():
            with self.subTest(filtro=slug):
                shown = [p.slug for p in home_projects if slug == "todos" or slug in p.categories]
                expected = [p.slug for p in queryset[:HOME_PROJECTS_PER_FILTER]]
                self.assertEqual(shown[:HOME_PROJECTS_PER_FILTER], expected)

        # Os 4 projetos de ML mais antigos não estão entre os 6 de nenhum filtro.
        slugs = {p.slug for p in home_projects}
        for i in range(4):
            self.assertNotIn(f"ml-antigo-{i}", slugs)
        self.assertContains(resp, "data-project-card=", count=len(home_projects))

        latest = [p.slug for p in resp.context["latest_posts"]]
        expected_posts = PostPage.objects.live().order_by("-date", "-pk")[:HOME_LATEST_POSTS]
        self.assertEqual(len(latest), 3)
        self.assertEqual(latest, [p.slug for p in expected_posts])
        self.assertEqual(latest[0], "post-novo")

    def test_pagination(self):
        # 6 projetos: 5 na primeira página, 1 na segunda.
        resp = self.client.get("/projetos/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.context["pagina"].object_list), 5)

        resp = self.client.get("/projetos/pagina/2/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.context["pagina"].object_list), 1)

        for url in ["/projetos/pagina/3/", "/projetos/pagina/1/", "/blog/pagina/2/"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_article_flags(self):
        project = ProjectPage.objects.get(slug="olist")
        self.assertFalse(project.has_article)
        self.assertNotContains(self.client.get("/sitemap.xml"), "/projetos/olist/")

        # 400 palavras de texto = 2 min. As 2000 do código não contam.
        project = self.set_body(project, [
            ("text", "<p>" + " ".join(["palavra"] * 400) + "</p>"),
            ("code", {"language": "python", "code": " ".join(["x"] * 2000)}),
        ])
        self.assertTrue(project.has_article)
        self.assertEqual(project.reading_time, 2)
        self.assertContains(self.client.get("/sitemap.xml"), f"{SITE_URL}/projetos/olist/")

        # Só código: mínimo de 1 minuto.
        project = self.set_body(project, [("code", {"language": "python", "code": "x = 1"})])
        self.assertEqual(project.reading_time, 1)

    def test_i18n_urls(self):
        self.translate_home()

        pt = self.client.get("/")
        self.assertContains(pt, '<html lang="pt-BR">')
        self.assertEqual(pt.context["page"].locale.language_code, "pt-br")

        en = self.client.get("/en/")
        self.assertContains(en, '<html lang="en">')
        self.assertEqual(en.context["page"].locale.language_code, "en")

        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, f'hreflang="pt-br" href="{SITE_URL}/"')
        self.assertContains(sitemap, f'hreflang="en" href="{SITE_URL}/en/"')

    def test_language_switch(self):
        # Sem nenhuma página em inglês, o seletor e o hreflang não aparecem.
        resp = self.client.get("/")
        self.assertNotContains(resp, 'hreflang="en"')

        self.translate_site()
        pairs = [("/", "/en/"), ("/projetos/brawl/", "/en/projects/brawl/"),
                 ("/projetos/pagina/2/", "/en/projects/page/2/"), ("/blog/", "/en/blog/")]
        for pt, en in pairs:
            with self.subTest(pagina=pt):
                resp_pt, resp_en = self.client.get(pt), self.client.get(en)
                # Seletor: leva à mesma página no outro idioma e marca o idioma ativo.
                self.assertContains(resp_pt, f'href="{en}" hreflang="en"')
                self.assertContains(resp_pt, f'href="{pt}" hreflang="pt-BR" lang="pt-BR" title="Português" aria-current="true"')
                self.assertContains(resp_en, f'href="{pt}" hreflang="pt-BR"')
                self.assertContains(resp_en, f'href="{en}" hreflang="en" lang="en" title="English" aria-current="true"')
                # hreflang no <head>, com x-default apontando para o português.
                for resp in (resp_pt, resp_en):
                    self.assertContains(resp, f'<link rel="alternate" hreflang="pt-BR" href="{SITE_URL}{pt}">')
                    self.assertContains(resp, f'<link rel="alternate" hreflang="en" href="{SITE_URL}{en}">')
                    self.assertContains(resp, f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{pt}">')

        # Página ainda sem tradução: o EN leva à home em inglês, sem hreflang.
        self.add_project("so-em-portugues", dt.date(2027, 1, 1), ["ml"])
        resp = self.client.get("/projetos/so-em-portugues/")
        self.assertContains(resp, 'href="/en/" hreflang="en"')
        self.assertNotContains(resp, '<link rel="alternate"')

        # Interface traduzida pelo locale/en (precisa do .mo: make mensagens).
        resp = self.client.get("/en/")
        self.assertContains(resp, "Skip to content")
        self.assertNotContains(resp, "Pular para o conteúdo")

    def test_seo(self):
        # Home: título fixo, descrição da bio, canonical, Person no JSON-LD.
        html = self.client.get("/").content.decode()
        self.assertIn("<title>Arthur Carvalho — Cientista de Dados</title>", html)
        self.assertEqual(meta(html, "og:title"), "Arthur Carvalho — Cientista de Dados")
        self.assertTrue(meta(html, "description", attr="name"))
        self.assertIn(f'<link rel="canonical" href="{SITE_URL}/">', html)
        self.assertEqual(meta(html, "og:type"), "website")
        self.assertEqual(meta(html, "og:locale"), "pt_BR")
        self.assertEqual(json_ld(html)["@type"], "Person")
        # Capas do seed são SVG e não há imagem padrão: nenhuma og:image.
        self.assertIsNone(meta(html, "og:image"))

        # Artigo com capa JPEG: og:image absoluta em 1200×630, Article no JSON-LD.
        page = self.add_project("seo", dt.date(2027, 1, 1), ["ml"], body=[("text", "<p>Texto.</p>")])
        page.cover, page.cover_alt = make_jpeg("capa-seo"), "Capa do teste"
        page.save_revision().publish()
        html = self.client.get("/projetos/seo/").content.decode()
        self.assertEqual(meta(html, "og:type"), "article")
        self.assertEqual(meta(html, "og:title"), "Projeto seo")
        self.assertEqual(meta(html, "og:description"), "Resumo.")
        self.assertEqual(meta(html, "og:url"), f"{SITE_URL}/projetos/seo/")
        image = meta(html, "og:image")
        self.assertRegex(image, rf"^{SITE_URL}/media/images/capa-seo.*fill-1200x630.*\.jpg$")
        self.assertEqual((meta(html, "og:image:width"), meta(html, "og:image:height")), ("1200", "630"))
        self.assertEqual(meta(html, "og:image:alt"), "Capa do teste")
        data = json_ld(html)
        self.assertEqual((data["@type"], data["headline"], data["datePublished"], data["image"]),
                         ("Article", "Projeto seo", "2027-01-01", image))

        # Sem capa utilizável, vale a imagem padrão das configurações.
        site_settings = SiteSettings.for_site(self.home.get_site())
        site_settings.share_image = make_jpeg("padrao")
        site_settings.save()
        html = self.client.get("/projetos/brawl/").content.decode()
        self.assertIn("/media/images/padrao", meta(html, "og:image"))
        self.assertIsNone(json_ld(html), "projeto sem artigo não leva Article")

        # Canonical da página 2 da lista; a 404 não tem canonical.
        html = self.client.get("/projetos/pagina/2/").content.decode()
        self.assertIn(f'<link rel="canonical" href="{SITE_URL}/projetos/pagina/2/">', html)
        self.assertNotIn('rel="canonical"', self.client.get("/nao-existe/").content.decode())

        # Título com </script> não fecha o <script> do JSON-LD.
        page.title = "A </script><b>x</b>"
        page.save_revision().publish()
        html = self.client.get("/projetos/seo/").content.decode()
        self.assertEqual(json_ld(html)["headline"], "A </script><b>x</b>")
        self.assertNotIn("</script><b>", html)

        # Inglês: og:locale en_US.
        self.translate_home()
        self.assertEqual(meta(self.client.get("/en/").content.decode(), "og:locale"), "en_US")

    def test_contact_form(self):
        # Sem chave: nenhum campo do Web3Forms, e o home.js cai no mailto.
        resp = self.client.get("/")
        self.assertNotContains(resp, 'name="access_key"')
        self.assertNotContains(resp, 'name="botcheck"')

        site_settings = SiteSettings.for_site(self.home.get_site())
        site_settings.web3forms_key = "chave-de-teste"
        site_settings.save()

        resp = self.client.get("/")
        form = resp.content.decode().split('id="contact-form"')[1].split("</form>")[0]
        for field in (
            '<input type="hidden" name="access_key" value="chave-de-teste">',
            '<input type="hidden" name="from_name" value="Portfólio arthurcarvalho.me">',
            '<input type="hidden" name="subject" value="Contato pelo portfólio">',
            'name="botcheck"',
        ):
            self.assertIn(field, form)
        # O e-mail precisa se chamar "email": o Web3Forms usa esse campo como resposta.
        self.assertIn('name="email"', form)

    def test_code_not_translated(self):
        code = 'import pandas as pd\ndf = pd.read_csv("vendas.csv")\nprint(df.shape)'
        project = self.set_body(ProjectPage.objects.get(slug="olist"), [
            ("text", "<p>Texto que vai para a tradução.</p>"),
            ("code", {"language": "python", "code": code}),
        ])

        source, _created = TranslationSource.get_or_create_from_instance(project)
        strings = [
            s.string.data
            for s in StringSegment.objects.filter(source=source).select_related("string")
        ]

        # Controle: o texto comum é extraído; senão o teste passaria à toa.
        self.assertIn("Texto que vai para a tradução.", strings)
        self.assertFalse([s for s in strings if "read_csv" in s], "código foi para a tradução")
        self.assertNotIn(project.stack, strings)
        for tech in project.stack_list:
            self.assertNotIn(tech, strings)

    def test_export(self):
        self.translate_home()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "build"
            with self.static_with_css(tmp):
                call_command("exportar_site", saida=str(out), stdout=StringIO())

            for name in ["index.html", "en/index.html", "404.html", "robots.txt",
                         "sitemap.xml", "projetos/pagina/2/index.html"]:
                with self.subTest(arquivo=name):
                    self.assertTrue((out / name).is_file())
            self.assertFalse(list(out.rglob("original_images")))
            self.assertIn(f"Sitemap: {SITE_URL}/sitemap.xml", (out / "robots.txt").read_text())

            # URLs do site antigo: página que redireciona, com canonical no endereço novo.
            old = (out / "projects/0-brawl-stars.html").read_text()
            self.assertIn('<meta http-equiv="refresh" content="0; url=/projetos/brawl/">', old)
            self.assertIn(f'<link rel="canonical" href="{SITE_URL}/projetos/brawl/">', old)
            about = (out / "about/index.html").read_text()
            self.assertIn('content="0; url=/#sobre"', about)
            self.assertIn(f'href="{SITE_URL}/"', about)  # canonical sem o #

    def test_export_fails_on_broken_redirect(self):
        redirects = {**TEST_REDIRECTS, "/velho.html": "/projetos/nao-existe/"}
        with tempfile.TemporaryDirectory() as tmp:
            with self.static_with_css(tmp), override_settings(OLD_URL_REDIRECTS=redirects), \
                    self.assertRaisesMessage(CommandError, "velho.html -> /projetos/nao-existe/"):
                call_command("exportar_site", saida=str(Path(tmp) / "build"), stdout=StringIO())

    def test_import_markdown(self):
        """Passo 4 da Fase 11: os dois arquivos do kit, com todos os recursos."""
        images_before = get_image_model().objects.count()
        out = StringIO()
        call_command("importar_markdown", str(KIT_ARTICLES / "all-insurance.md"),
                     tipo="projeto", projeto="allinsurance", stdout=out)
        page = ProjectPage.objects.get(slug="allinsurance")
        self.assertTrue(page.has_article)
        self.assertEqual(page.summary, "Como transformar a base de clientes do plano de saúde em uma "
                                       "lista de ligações ordenada pela chance de compra do seguro auto.")
        types = {block.block_type for block in page.body}
        self.assertTrue({"text", "code", "table"} <= types, types)

        # Já tem artigo: sem --atualizar, recusa; com --manter-resumo, o resumo fica.
        with self.assertRaisesMessage(CommandError, "já tem artigo"):
            call_command("importar_markdown", str(KIT_ARTICLES / "all-insurance.md"),
                         tipo="projeto", projeto="allinsurance", stdout=StringIO())
        page.summary = "Resumo do card."
        page.save_revision().publish()
        call_command("importar_markdown", str(KIT_ARTICLES / "all-insurance.md"), tipo="projeto",
                     projeto="allinsurance", atualizar=True, manter_resumo=True, stdout=StringIO())
        self.assertEqual(ProjectPage.objects.get(slug="allinsurance").summary, "Resumo do card.")

        # modelo.md como post de rascunho: categoria criada, nada publicado.
        call_command("importar_markdown", str(KIT_ARTICLES / "modelo.md"),
                     tipo="post", rascunho=True, stdout=StringIO())
        post = PostPage.objects.get(slug="modelo")
        self.assertFalse(post.live)
        self.assertEqual(post.category.name, "Guia")
        body = post.get_latest_revision_as_object().body
        types = [block.block_type for block in body]
        for kind in ("text", "code", "image", "callout", "table"):
            self.assertIn(kind, types)
        widths = [b.value["width"] for b in body if b.block_type == "image"]
        self.assertEqual(widths[:3], ["50", "50", "100"])  # 45%, 320 px e sem largura
        self.assertEqual(self.client.get("/blog/modelo/").status_code, 404)

        # As capas do kit já estavam no banco (criar_estrutura): reaproveitadas, sem cópia.
        self.assertEqual(get_image_model().objects.count(), images_before)

    def test_export_fails_on_broken_link(self):
        self.set_body(ProjectPage.objects.get(slug="olist"), [
            ("text", '<p><a href="/pagina-que-nao-existe/">link quebrado</a></p>'),
        ])
        with tempfile.TemporaryDirectory() as tmp:
            with self.static_with_css(tmp), self.assertRaisesMessage(
                CommandError, "projetos/olist/index.html -> /pagina-que-nao-existe/"
            ):
                call_command("exportar_site", saida=str(Path(tmp) / "build"), stdout=StringIO())

    def static_with_css(self, tmp):
        """static/ com um site.css garantido.

        O site.css é gerado pelo Tailwind e fica fora do Git. Num clone novo ele
        não existe, e a checagem de links da exportação acusaria a falta dele.
        """
        static = Path(tmp) / "static"
        shutil.copytree(Path(settings.BASE_DIR) / "static", static)
        css = static / "css" / "site.css"
        if not css.exists():
            css.write_text("", encoding="utf-8")
        return override_settings(STATICFILES_DIRS=[static])
