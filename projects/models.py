from django.db import models
from modelcluster.fields import ParentalKey
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.models import Orderable, Page
from wagtail_localize.fields import SynchronizedField

from core.choices import PROJECT_CATEGORIES, PROJECT_STATUS
from core.models import ArticlePage, PaginatedIndexMixin


class ProjectIndexPage(PaginatedIndexMixin, Page):
    intro = models.TextField("Texto de apoio", blank=True)

    content_panels = Page.content_panels + [FieldPanel("intro")]

    parent_page_types = ["home.HomePage"]
    subpage_types = ["projects.ProjectPage"]

    class Meta:
        verbose_name = "Lista de projetos"

    def get_items(self):
        return ProjectPage.objects.child_of(self).live().public().order_by("-date", "-pk")


class ProjectCategory(Orderable):
    """Categoria de um projeto. Filho Orderable em vez de ManyToMany porque o
    wagtail-localize ignora ManyToMany e as categorias não chegariam ao inglês."""

    page = ParentalKey("projects.ProjectPage", related_name="category_items", on_delete=models.CASCADE)
    category = models.CharField("Categoria", max_length=20, choices=PROJECT_CATEGORIES)

    panels = [FieldPanel("category")]

    class Meta(Orderable.Meta):
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"


class ProjectPage(ArticlePage):
    status = models.CharField("Status", max_length=20, choices=PROJECT_STATUS)
    stack = models.CharField(
        "Stack", max_length=255, help_text="Separado por vírgula. Ex.: Python, Pandas, Scikit-Learn"
    )
    problem = models.TextField("O problema")
    approach = models.TextField("Abordagem", help_text="Um item por linha.")
    github_url = models.URLField("GitHub", blank=True)
    demo_url = models.URLField("Demo", blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("summary"),
        FieldPanel("date"),
        InlinePanel("category_items", min_num=1, label="Categorias (a primeira é a principal)"),
        FieldPanel("status"),
        FieldPanel("stack"),
        MultiFieldPanel([FieldPanel("cover"), FieldPanel("cover_alt")], heading="Capa"),
        MultiFieldPanel(
            [FieldPanel("problem"), FieldPanel("approach")], heading="Modal da página inicial"
        ),
        MultiFieldPanel([FieldPanel("github_url"), FieldPanel("demo_url")], heading="Links"),
        FieldPanel("body"),
    ]

    override_translatable_fields = [SynchronizedField("stack")]

    parent_page_types = ["projects.ProjectIndexPage"]
    subpage_types = []

    class Meta:
        verbose_name = "Projeto"

    @property
    def categories(self):
        """Slugs das categorias, na ordem: a primeira é a principal."""
        return [item.category for item in self.category_items.all()]

    @property
    def primary_category_label(self):
        first = self.category_items.first()
        return first.get_category_display() if first else ""

    @property
    def stack_list(self):
        return [s.strip() for s in self.stack.split(",") if s.strip()]

    @property
    def approach_list(self):
        return [line.strip() for line in self.approach.splitlines() if line.strip()]

    def modal_data(self):
        """Dados do modal da home, com as mesmas chaves do objeto PROJECTS do protótipo."""
        return {
            "title": self.title,
            "cat": str(self.primary_category_label),
            "year": str(self.year),
            "status": str(self.get_status_display()),
            "problem": self.problem,
            "approach": self.approach_list,
            "stack": self.stack_list,
            "repo": self.github_url,
            "demo": self.demo_url,
            "article": self.url if self.has_article else "",
        }
