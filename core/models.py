import math

from django.core.paginator import Paginator
from django.db import models
from django.http import Http404
from django.utils.html import strip_tags
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.contrib.routable_page.models import RoutablePageMixin, path, re_path
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import StreamField
from wagtail.models import Page, TranslatableMixin
from wagtail.snippets.models import register_snippet

from .blocks import ArticleStreamBlock

WORDS_PER_MINUTE = 200


@register_setting(icon="cog")
class SiteSettings(BaseSiteSetting):
    """Dados do site que aparecem no header, no rodapé e nos botões de download."""

    email = models.EmailField("E-mail")
    github_url = models.URLField("GitHub", default="https://github.com/oarthurcarvalho")
    linkedin_url = models.URLField("LinkedIn", blank=True)
    web3forms_key = models.CharField(
        "Chave do Web3Forms",
        max_length=64,
        blank=True,
        help_text="Chave pública do formulário de contato. Vazia: o formulário abre o app de e-mail.",
    )
    cv_pt = models.ForeignKey(
        "wagtaildocs.Document",
        verbose_name="Currículo em português (PDF)",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    cv_en = models.ForeignKey(
        "wagtaildocs.Document",
        verbose_name="Currículo em inglês (PDF)",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    share_image = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name="Imagem padrão de compartilhamento",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Usada no LinkedIn e outras redes quando a página não tem capa. Ideal: 1200 × 630.",
    )

    panels = [
        MultiFieldPanel(
            [FieldPanel("email"), FieldPanel("github_url"), FieldPanel("linkedin_url")],
            heading="Contato e redes",
        ),
        FieldPanel("web3forms_key"),
        MultiFieldPanel([FieldPanel("cv_pt"), FieldPanel("cv_en")], heading="Currículos"),
        FieldPanel("share_image"),
    ]

    class Meta:
        verbose_name = "Configurações do site"


@register_snippet
class PostCategory(TranslatableMixin, models.Model):
    """Categoria de post (Machine Learning, Cloud…). Traduzível: tem versão em cada idioma."""

    name = models.CharField("Nome", max_length=60)

    panels = [FieldPanel("name")]

    class Meta(TranslatableMixin.Meta):
        verbose_name = "Categoria de post"
        verbose_name_plural = "Categorias de post"

    def __str__(self):
        return self.name


class ArticlePage(Page):
    """Base dos projetos e dos posts: resumo, data, capa e corpo em blocos."""

    summary = models.TextField("Resumo", max_length=400)
    date = models.DateField("Data", help_text="Define a ordem nas listas: mais recente primeiro.")
    cover = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name="Capa",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="1600 × 900, WebP.",
    )
    cover_alt = models.CharField(
        "Texto alternativo da capa",
        max_length=200,
        blank=True,
        help_text="Deixe vazio se a capa for só decorativa.",
    )
    body = StreamField(ArticleStreamBlock(), blank=True, verbose_name="Corpo do artigo")

    class Meta:
        abstract = True

    @property
    def has_article(self):
        """Sem blocos no corpo, os botões mostram "Artigo em breve"."""
        return len(self.body) > 0

    @property
    def year(self):
        return self.date.year

    @property
    def reading_time(self):
        """Minutos de leitura: palavras fora dos blocos de código ÷ 200, no mínimo 1."""
        words = sum(
            len(strip_tags(str(block.render())).split())
            for block in self.body
            if block.block_type != "code"
        )
        return max(1, round(words / WORDS_PER_MINUTE))

    def get_sitemap_urls(self, request=None):
        if not self.has_article:
            return []
        return super().get_sitemap_urls(request)


class PaginatedIndexMixin(RoutablePageMixin):
    """Lista paginada em URLs estáticas: /projetos/pagina/2/ e /en/projects/page/2/.

    Sem ?pagina=, porque o site publicado é HTML estático e não lê query string.
    """

    per_page = 5

    def get_items(self):
        raise NotImplementedError

    def page_segment(self):
        return "pagina" if self.locale.language_code.startswith("pt") else "page"

    def num_pages(self):
        return max(1, math.ceil(self.get_items().count() / self.per_page))

    def page_url(self, n):
        return self.url if n == 1 else f"{self.url}{self.page_segment()}/{n}/"

    def render_list(self, request, n):
        paginator = Paginator(self.get_items(), self.per_page)
        if n < 1 or n > paginator.num_pages:
            raise Http404
        pagina = paginator.page(n)
        return self.render(request, context_overrides={
            "pagina": pagina,
            "pages": [(i, self.page_url(i)) for i in paginator.page_range],
            "prev_url": self.page_url(n - 1) if pagina.has_previous() else None,
            "next_url": self.page_url(n + 1) if pagina.has_next() else None,
        })

    @path("")
    def first_page(self, request):
        return self.render_list(request, 1)

    @re_path(r"^(?:pagina|page)/(?P<n>\d+)/$")
    def nth_page(self, request, n):
        if int(n) == 1:
            raise Http404  # a página 1 é a própria URL da lista
        return self.render_list(request, int(n))
