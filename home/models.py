from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page
from wagtail_localize.fields import SynchronizedField

from core.blocks import AboutStepBlock, SkillGroupBlock
from core.choices import PROJECT_CATEGORIES

HOME_PROJECTS_PER_FILTER = 6
HOME_LATEST_POSTS = 3


class HomePage(Page):
    hero_title = models.CharField(
        "Título (início)", max_length=120, help_text='Ex.: "Olá, eu sou Arthur e sou"'
    )
    hero_highlight = models.CharField(
        "Título (parte em âmbar)", max_length=60, help_text='Ex.: "Cientista de Dados"'
    )
    hero_bio = RichTextField("Bio", features=["bold", "italic", "link"])
    photo = models.ForeignKey(
        "wagtailimages.Image",
        verbose_name="Foto",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Quadrada. Sem foto, aparece o círculo com as iniciais.",
    )
    about_intro = models.TextField("Sobre: introdução")
    about_steps = StreamField(
        [("step", AboutStepBlock())], min_num=3, max_num=3, verbose_name="Sobre: etapas"
    )
    skills_intro = models.TextField("Skills: introdução")
    skills = StreamField([("group", SkillGroupBlock())], verbose_name="Skills")
    projects_intro = models.TextField("Projetos: introdução")
    blog_intro = models.TextField("Blog: introdução")
    contact_intro = models.TextField("Contato: introdução")

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [FieldPanel("hero_title"), FieldPanel("hero_highlight"), FieldPanel("hero_bio"),
             FieldPanel("photo")],
            heading="Início",
        ),
        MultiFieldPanel([FieldPanel("about_intro"), FieldPanel("about_steps")], heading="Sobre"),
        MultiFieldPanel([FieldPanel("skills_intro"), FieldPanel("skills")], heading="Skills"),
        MultiFieldPanel(
            [FieldPanel("projects_intro"), FieldPanel("blog_intro"), FieldPanel("contact_intro")],
            heading="Introduções das seções",
        ),
    ]

    # Nomes de tecnologias são iguais nos dois idiomas: copiados, não traduzidos.
    override_translatable_fields = [SynchronizedField("skills")]

    # Sem max_count: a versão em inglês também é uma HomePage.
    parent_page_types = ["wagtailcore.Page"]
    subpage_types = ["projects.ProjectIndexPage", "blog.BlogIndexPage"]

    class Meta:
        verbose_name = "Página inicial"

    def get_context(self, request, *args, **kwargs):
        from blog.models import BlogIndexPage, PostPage
        from projects.models import ProjectIndexPage, ProjectPage

        context = super().get_context(request, *args, **kwargs)

        projects = (
            ProjectPage.objects.live().public().filter(locale=self.locale)
            .order_by("-date", "-pk").prefetch_related("category_items")
        )
        # O JS esconde os excedentes de cada filtro, então o HTML traz todos os
        # candidatos: os 6 mais recentes de "Todos" e os 6 de cada categoria.
        chosen = {p.pk: p for p in projects[:HOME_PROJECTS_PER_FILTER]}
        for slug, _label in PROJECT_CATEGORIES:
            for p in projects.filter(category_items__category=slug).distinct()[:HOME_PROJECTS_PER_FILTER]:
                chosen.setdefault(p.pk, p)
        home_projects = sorted(chosen.values(), key=lambda p: (p.date, p.pk), reverse=True)

        context.update({
            "home_projects": home_projects,
            "projects_data": {p.slug: p.modal_data() for p in home_projects},
            "latest_posts": PostPage.objects.live().public().filter(locale=self.locale)
                            .order_by("-date", "-pk")[:HOME_LATEST_POSTS],
            "projects_index": ProjectIndexPage.objects.child_of(self).live().first(),
            "blog_index": BlogIndexPage.objects.child_of(self).live().first(),
        })
        return context
