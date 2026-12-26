import json
import re

from django import template
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import format_html_join, strip_tags
from django.utils.safestring import mark_safe
from django.utils.translation import gettext
from markdown_it import MarkdownIt
from wagtail.models import Locale, Page, Site

from core.models import SiteSettings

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

    A url é a tradução publicada da página atual (na página 2+ de uma lista, a
    mesma página da lista traduzida); sem ela, a home do idioma.
    Um idioma sem home publicada fica de fora, para o site exportado não ter
    link quebrado. Com um idioma só, o template esconde o seletor.
    """
    site = Site.objects.select_related("root_page").filter(is_default_site=True).first()
    if site is None:
        return []
    page = context.get("page")
    n = _list_page_number(context)
    active = Locale.get_active()
    links = []
    for code, name in settings.WAGTAIL_CONTENT_LANGUAGES:
        locale = Locale.objects.filter(language_code=code).first()
        if locale is None:
            continue
        url = None
        if isinstance(page, Page):
            translation = page.get_translation_or_none(locale)
            if translation is not None and translation.live:
                url = _translation_path(translation.specific, n)
        if url is None:
            home = site.root_page.get_translation_or_none(locale)
            if home is None or not home.live:
                continue
            url = home.url
        pt = code.startswith("pt")
        links.append({
            "code": code,
            "short": "PT" if pt else "EN",
            "title": name,
            "lang": "pt-BR" if pt else "en",
            "url": url,
            "active": locale.pk == active.pk,
        })
    return links


def _list_page_number(context):
    """Número da página numa lista paginada (1 fora das listas)."""
    return getattr(context.get("pagina"), "number", 1)


def _translation_path(translation, n):
    """Caminho da tradução; na página n de uma lista, a página n da lista traduzida."""
    if n > 1 and hasattr(translation, "page_url") and translation.num_pages() >= n:
        return translation.page_url(n)
    return translation.url


@register.simple_tag(takes_context=True)
def alternate_links(context):
    """Links hreflang do <head>: um por versão publicada da página, mais x-default.

    Nas páginas 2+ das listas, aponta para a mesma página da lista traduzida.
    Sem tradução publicada, não devolve nada.
    """
    page = context.get("page")
    if not isinstance(page, Page):
        return []
    n = _list_page_number(context)
    links = []
    for t in page.get_translations(inclusive=True).live().specific():
        if n > 1 and t.num_pages() < n:
            continue  # a lista traduzida ainda não tem essa página
        url = t.get_site().root_url + _translation_path(t, n)
        pt = t.locale.language_code.startswith("pt")
        links.append({"hreflang": "pt-BR" if pt else "en", "url": url})
    if len(links) < 2:
        return []
    links.sort(key=lambda link: link["hreflang"] != "pt-BR")  # português primeiro
    links.append({"hreflang": "x-default", "url": links[0]["url"]})
    return links


SITE_NAME = "Arthur Carvalho"
OG_IMAGE_SPEC = "fill-1200x630|format-jpeg"  # JPEG: algumas redes não mostram WebP na prévia


@register.simple_tag(takes_context=True)
def seo_meta(context):
    """Dados do <head> para buscadores e redes sociais (includes/seo.html).

    Devolve title, description, canonical, og_type, og_locale, image (url, width,
    height, alt) e json_ld (o <script> pronto). URLs sempre absolutas, com o
    root_url do Site: no site estático não há servidor para completar o domínio.
    """
    page = context.get("page")
    request = context.get("request")
    if not isinstance(page, Page) or request is None:
        return {}
    page = page.specific
    site = page.get_site()
    root_url = site.root_url
    site_settings = SiteSettings.for_site(site)
    is_home = page.depth == 2  # filha direta da raiz: a home de cada idioma
    is_article = hasattr(page, "has_article")

    if is_home:
        title = f"{SITE_NAME} — {gettext('Cientista de Dados')}"
    else:
        title = page.seo_title or page.title

    meta = {
        "title": title,
        "description": _description(page),
        "canonical": root_url + request.path,
        "og_type": "article" if is_article else "website",
        "og_locale": "pt_BR" if page.locale.language_code.startswith("pt") else "en_US",
        "site_name": SITE_NAME,
        "image": _og_image(page, site_settings, root_url),
    }
    meta["json_ld"] = _json_ld(page, site_settings, meta, root_url, is_home, is_article)
    return meta


def _description(page):
    """search_description; sem ela, o resumo (artigos), o texto de apoio (listas)
    ou a bio (home), nessa ordem."""
    for value in (
        page.search_description,
        getattr(page, "summary", ""),
        getattr(page, "intro", ""),
        strip_tags(str(getattr(page, "hero_bio", ""))),
    ):
        if value and value.strip():
            return " ".join(value.split())
    return ""


def _og_image(page, site_settings, root_url):
    """Capa da página em 1200×630 JPEG; sem capa, a imagem padrão das configurações.

    Capas em SVG (as provisórias do kit) ficam de fora: as redes não mostram SVG
    na prévia e o Wagtail não converte SVG para JPEG.
    """
    candidates = [
        (getattr(page, "cover", None), getattr(page, "cover_alt", "")),
        (site_settings.share_image, ""),
    ]
    for image, alt in candidates:
        if image is not None and not image.is_svg():
            r = image.get_rendition(OG_IMAGE_SPEC)
            return {"url": root_url + r.url, "width": r.width, "height": r.height, "alt": alt}
    return None


def _json_ld(page, site_settings, meta, root_url, is_home, is_article):
    """Dados estruturados (schema.org): Person na home, Article nos artigos."""
    home_url = root_url + page.get_site().root_page.localized.url
    if is_home:
        data = {
            "@context": "https://schema.org",
            "@type": "Person",
            "name": SITE_NAME,
            "url": meta["canonical"],
            "jobTitle": page.hero_highlight,
            "sameAs": [u for u in (site_settings.github_url, site_settings.linkedin_url) if u],
        }
        if page.photo and not page.photo.is_svg():
            data["image"] = root_url + page.photo.get_rendition("fill-736x736|format-jpeg").url
    elif is_article and page.has_article:
        data = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": page.title,
            "description": meta["description"],
            "datePublished": page.date.isoformat(),
            "inLanguage": "pt-BR" if meta["og_locale"] == "pt_BR" else "en",
            "url": meta["canonical"],
            "author": {"@type": "Person", "name": SITE_NAME, "url": home_url},
        }
        if meta["image"]:
            data["image"] = meta["image"]["url"]
    else:
        return ""
    # Escapa <, > e & como o json_script do Django: o texto nunca fecha o <script>.
    payload = json.dumps(data, ensure_ascii=False).translate(_JSON_SCRIPT_ESCAPES)
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


_JSON_SCRIPT_ESCAPES = {ord(">"): "\\u003E", ord("<"): "\\u003C", ord("&"): "\\u0026"}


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
