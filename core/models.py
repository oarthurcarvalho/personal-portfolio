from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting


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
