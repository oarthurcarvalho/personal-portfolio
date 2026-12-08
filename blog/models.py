from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.models import Page

from core.models import ArticlePage, PaginatedIndexMixin


class BlogIndexPage(PaginatedIndexMixin, Page):
    intro = models.TextField("Texto de apoio", blank=True)

    content_panels = Page.content_panels + [FieldPanel("intro")]

    parent_page_types = ["home.HomePage"]
    subpage_types = ["blog.PostPage"]

    class Meta:
        verbose_name = "Lista de posts"

    def get_items(self):
        return PostPage.objects.child_of(self).live().public().order_by("-date", "-pk")


class PostPage(ArticlePage):
    # FK para um snippet traduzível: ao traduzir o post, o wagtail-localize
    # cria sozinho a tradução da categoria.
    category = models.ForeignKey(
        "core.PostCategory", verbose_name="Categoria", on_delete=models.PROTECT, related_name="+"
    )

    content_panels = Page.content_panels + [
        FieldPanel("summary"),
        FieldPanel("date"),
        FieldPanel("category"),
        MultiFieldPanel([FieldPanel("cover"), FieldPanel("cover_alt")], heading="Capa"),
        FieldPanel("body"),
    ]

    parent_page_types = ["blog.BlogIndexPage"]
    subpage_types = []

    class Meta:
        verbose_name = "Post"
