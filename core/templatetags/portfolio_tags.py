import re

from django import template
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import format_html_join
from django.utils.safestring import mark_safe
from markdown_it import MarkdownIt
from wagtail.models import Locale, Page, Site

register = template.Library()

_markdown = MarkdownIt("commonmark", {"html": False}).enable("table")
_SVG_SIZE = re.compile(r'\swidth="\d+"\sheight="\d+"')


@register.simple_tag
def home_url():
    """URL da página inicial no idioma ativo: "/" em português, "/en/" em inglês."""
    site = Site.objects.select_related("root_page").filter(is_default_site=True).first()
    if site is None:
        return "/"
    return site.root_page.localized.url or "/"


@register.simple_tag(takes_context=True)
def language_links(context):
    """Links do seletor PT | EN, um por idioma com home publicada.

    A url é a tradução publicada da página atual; sem ela, a home do idioma.
    Um idioma sem home publicada fica de fora, para o site exportado não ter
    link quebrado. Com um idioma só, o template esconde o seletor.
    """
    site = Site.objects.select_related("root_page").filter(is_default_site=True).first()
    if site is None:
        return []
    page = context.get("page")
    active = Locale.get_active()
    links = []
    for code, name in settings.WAGTAIL_CONTENT_LANGUAGES:
        locale = Locale.objects.filter(language_code=code).first()
        if locale is None:
            continue
        target = page.get_translation_or_none(locale) if isinstance(page, Page) else None
        if target is None or not target.live:
            target = site.root_page.get_translation_or_none(locale)
        if target is None or not target.live:
            continue
        pt = code.startswith("pt")
        links.append({
            "code": code,
            "short": "PT" if pt else "EN",
            "title": name,
            "lang": "pt-BR" if pt else "en",
            "url": target.url,
            "active": locale.pk == active.pk,
        })
    return links


@register.filter
def split(value, sep=None):
    """Separa o texto por espaço (ou por sep). Usado nas classes do Devicon."""
    return str(value or "").split(sep)


@register.filter
def markdown_table(value):
    """Renderiza a tabela escrita em Markdown. html=False descarta HTML solto do texto."""
    return mark_safe(_markdown.render(value or ""))


@register.simple_tag
def icon(name, size=24, stroke_width=None, **attrs):
    """Ícone SVG do kit, inline, com tamanho e atributos extras.

    Os SVGs de templates/icons/ usam currentColor e por isso precisam entrar
    inline (em <img>, a cor do texto não chega). Exemplos:
        {% icon "github" size=20 %}
        {% icon "fechar" size=22 id="icon-close" class="hidden" %}
        {% icon "seta-direita" size=16 stroke_width="2.2" %}
    """
    svg = render_to_string(f"icons/{name}.svg").strip()
    extra = format_html_join("", ' {}="{}"', attrs.items())
    head = f' aria-hidden="true" width="{size}" height="{size}"{extra}'
    svg, n = _SVG_SIZE.subn(head, svg, count=1)
    if n != 1:
        raise template.TemplateSyntaxError(f"icons/{name}.svg sem width/height")
    if stroke_width is not None:
        svg = svg.replace('stroke-width="2"', f'stroke-width="{stroke_width}"', 1)
    return mark_safe(svg)
