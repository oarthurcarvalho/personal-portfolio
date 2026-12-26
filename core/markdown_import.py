"""Converte um artigo em Markdown nos blocos do StreamField do ArticlePage.

Usado pelo comando importar_markdown (Fase 11). Aceita os dois formatos que
existem: o modelo do kit (design/kit/prototipo/artigos/modelo.md) e os arquivos
do site antigo em Jekyll, que trazem as imagens em HTML:

    <p align="center">
      <img src="../assets/x.png" alt="..." width="600"><br>
      <em>Figura 1: legenda</em>
    </p>

A conversão não toca no banco: quem chama passa load_image(src), que devolve a
imagem do Wagtail ou None (imagem externa, pulada com aviso).
"""
import re
from html import unescape

from django.utils.html import strip_tags
from markdown_it import MarkdownIt
from mdit_py_plugins.tasklists import tasklists_plugin

from .blocks import CODE_LANGUAGES

_md = MarkdownIt("commonmark", {"html": True}).enable("table").use(tasklists_plugin)

CODE_LANGUAGE_SLUGS = {slug for slug, _label in CODE_LANGUAGES}
CODE_ALIASES = {
    "py": "python", "python3": "python", "sh": "bash", "shell": "bash", "zsh": "bash",
    "console": "bash", "js": "javascript", "html": "xml", "yml": "yaml",
    "text": "plaintext", "txt": "plaintext", "markdown": "plaintext", "md": "plaintext",
}

IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.I)
ATTR_RE = re.compile(r"""([a-zA-Z-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
EXTERNAL_RE = re.compile(r"^(?:https?:)?//", re.I)


def is_external(src):
    return bool(EXTERNAL_RE.match(src))


def width_choice(raw):
    """Largura do site antigo ("60%", "600", "480px") → 50, 75 ou 100 (% da coluna)."""
    raw = (raw or "").strip().lower()
    if not raw:
        return "100"
    number = re.match(r"[\d.]+", raw)
    if not number:
        return "100"
    value = float(number.group())
    if raw.endswith("%"):
        return "50" if value <= 60 else "75" if value <= 87 else "100"
    return "50" if value <= 400 else "75" if value <= 600 else "100"


def code_language(info):
    """Linguagem do bloco ``` → (slug da lista, conhecida?). Fora da lista: plaintext."""
    raw = info.split()[0].lower() if info and info.strip() else ""
    lang = CODE_ALIASES.get(raw, raw)
    if lang in CODE_LANGUAGE_SLUGS:
        return lang, True
    return "plaintext", not raw


class Converter:
    def __init__(self, load_image):
        self.load_image = load_image
        self.warnings = []
        self.blocks = []
        self._text = []  # HTML acumulado até o próximo bloco que não é texto

    # ---------------------------------------------------------------- API

    def convert(self, markdown):
        tokens = _md.parse(markdown)
        lines = markdown.splitlines()
        groups = list(_top_level_groups(tokens))
        for index, group in enumerate(groups):
            self._handle(group, lines, first=index == 0, last=index == len(groups) - 1)
        self._flush()
        return self.blocks

    # ---------------------------------------------------------- por grupo

    def _handle(self, group, lines, first, last):
        head = group[0]
        kind = head.type
        if kind in ("fence", "code_block"):
            lang, known = code_language(head.info if kind == "fence" else "")
            if not known:
                self.warnings.append(f"linguagem {head.info.split()[0]!r} fora da lista: plaintext")
            self._emit("code", {"language": lang, "code": head.content.rstrip("\n")})
        elif kind == "table_open":
            start, end = head.map
            self._emit("table", {"markdown": "\n".join(lines[start:end]).strip(), "caption": ""})
        elif kind == "blockquote_open":
            self._emit("callout", self._render(group[1:-1]).strip())
        elif kind == "html_block":
            self._html_block(head.content)
        elif kind == "paragraph_open" and self._image_paragraph(group[1]):
            pass
        elif kind == "heading_open" and head.tag == "h1":
            if first:
                return  # o título já está no cabeçalho do artigo
            self.warnings.append("título # virou ## (o h1 da página é o título do artigo)")
            group[0].tag = group[-1].tag = "h2"
            self._text.append(self._render(group))
        elif kind == "hr" and last:
            return  # linha horizontal solta no fim do arquivo
        else:
            self._text.append(self._render(group))

    def _image_paragraph(self, inline):
        """Parágrafo só com imagem (ou imagem dentro de link, como os badges)."""
        children = [c for c in inline.children
                    if not (c.type == "text" and not c.content.strip()) and c.type != "softbreak"]
        types = [c.type for c in children]
        if types == ["image"]:
            image = children[0]
        elif types == ["link_open", "image", "link_close"]:
            image = children[1]
        else:
            return False
        src = image.attrs.get("src", "")
        alt = "".join(c.content for c in image.children or []) or image.content
        alt, _, width = alt.partition("|")
        self._image_block(src, alt.strip(), image.attrs.get("title") or "", width_choice(width))
        return True

    def _html_block(self, html):
        html = COMMENT_RE.sub("", html)
        tags = IMG_TAG_RE.findall(html)
        if not tags:
            if html.strip():
                self.warnings.append(f"HTML mantido como texto: {html.strip()[:60]!r}")
                self._text.append(html)
            return
        images = []
        for tag in tags:
            attrs = {m.group(1).lower(): unescape(m.group(2) or m.group(3) or "")
                     for m in ATTR_RE.finditer(tag)}
            src = attrs.get("src", "")
            if is_external(src):
                self.warnings.append(f"imagem externa pulada: {src}")
                continue
            images.append(attrs)
        if not images:
            return
        # Legenda: o texto que sobra no bloco depois de tirar as imagens.
        caption = " ".join(unescape(strip_tags(IMG_TAG_RE.sub(" ", html))).split())
        if len(images) == 2:
            left, right = (self.load_image(a["src"]) for a in images)
            if left and right:
                self._emit("image_pair", {
                    "left": left, "left_alt": self._alt(images[0]),
                    "right": right, "right_alt": self._alt(images[1]),
                    "caption": caption,
                })
            return
        if len(images) > 2:
            self.warnings.append(f"{len(images)} imagens num bloco HTML: uma por bloco")
        for i, attrs in enumerate(images):
            self._image_block(attrs["src"], attrs.get("alt", ""),
                              caption if i == len(images) - 1 else "", width_choice(attrs.get("width")))

    # ------------------------------------------------------------ ajudantes

    def _image_block(self, src, alt, caption, width):
        if is_external(src):
            self.warnings.append(f"imagem externa pulada: {src}")
            return
        image = self.load_image(src)
        if image is None:
            return
        self._emit("image", {"image": image, "alt": alt or self._fallback_alt(src, caption),
                             "caption": caption, "width": width})

    def _alt(self, attrs):
        return attrs.get("alt") or self._fallback_alt(attrs["src"], "")

    def _fallback_alt(self, src, caption):
        alt = caption or src.rsplit("/", 1)[-1].rsplit(".", 1)[0].replace("-", " ").replace("_", " ")
        self.warnings.append(f"imagem sem texto alternativo ({src}): usei {alt!r}, revise")
        return alt

    def _render(self, tokens):
        return _md.renderer.render(tokens, _md.options, {})

    def _emit(self, block_type, value):
        self._flush()
        self.blocks.append((block_type, value))

    def _flush(self):
        html = "".join(self._text).strip()
        if html:
            self.blocks.append(("text", html))
        self._text = []


def _top_level_groups(tokens):
    """Agrupa os tokens de bloco: cada grupo vai de um token de nível 0 até o seu fechamento."""
    group, depth = [], 0
    for token in tokens:
        group.append(token)
        depth += token.nesting
        if depth == 0:
            yield group
            group = []


def convert(markdown, load_image):
    """Atalho: devolve (blocos, avisos)."""
    converter = Converter(load_image)
    blocks = converter.convert(markdown)
    return blocks, converter.warnings
