import re

from django import template
from django.template.loader import render_to_string
from django.utils.html import format_html_join
from django.utils.safestring import mark_safe
from markdown_it import MarkdownIt
from wagtail.models import Site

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
