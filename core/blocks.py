from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock

RICH_FEATURES = ["h2", "h3", "h4", "bold", "italic", "link", "ol", "ul", "code", "hr"]

CODE_LANGUAGES = [
    ("python", "Python"), ("sql", "SQL"), ("bash", "Bash"), ("r", "R"),
    ("json", "JSON"), ("yaml", "YAML"), ("javascript", "JavaScript"),
    ("xml", "HTML/XML"), ("plaintext", "Texto"),
]


class CodeTextBlock(blocks.TextBlock):
    """Igual nos dois idiomas: o wagtail-localize não extrai nem envia ao DeepL."""

    def get_translatable_segments(self, value):
        return []

    def restore_translated_segments(self, value, segments):
        return value


class CodeBlock(blocks.StructBlock):
    language = blocks.ChoiceBlock(choices=CODE_LANGUAGES, default="python", label="Linguagem")
    code = CodeTextBlock(label="Código")

    class Meta:
        template = "blocks/code.html"
        icon = "code"
        label = "Código"


class ArticleImageBlock(blocks.StructBlock):
    image = ImageChooserBlock(label="Imagem")
    alt = blocks.CharBlock(label="Texto alternativo")
    caption = blocks.CharBlock(required=False, label="Legenda")
    width = blocks.ChoiceBlock(
        choices=[("50", "50%"), ("75", "75%"), ("100", "100%")], default="100", label="Largura"
    )

    class Meta:
        template = "blocks/image.html"
        icon = "image"
        label = "Imagem"


class ImagePairBlock(blocks.StructBlock):
    left = ImageChooserBlock(label="Imagem da esquerda")
    left_alt = blocks.CharBlock(label="Texto alternativo (esquerda)")
    right = ImageChooserBlock(label="Imagem da direita")
    right_alt = blocks.CharBlock(label="Texto alternativo (direita)")
    caption = blocks.CharBlock(required=False, label="Legenda")

    class Meta:
        template = "blocks/image_pair.html"
        icon = "image"
        label = "Duas imagens lado a lado"


class MarkdownTableBlock(blocks.StructBlock):
    markdown = blocks.TextBlock(
        label="Tabela em Markdown",
        help_text="| Coluna | Coluna |  /  |---|---|  /  | valor | valor |  "
                  "(dica: df.to_markdown(index=False))",
    )
    caption = blocks.CharBlock(required=False, label="Legenda")

    class Meta:
        template = "blocks/table.html"
        icon = "table"
        label = "Tabela"


class ArticleStreamBlock(blocks.StreamBlock):
    text = blocks.RichTextBlock(features=RICH_FEATURES, label="Texto")
    image = ArticleImageBlock()
    image_pair = ImagePairBlock()
    code = CodeBlock()
    callout = blocks.RichTextBlock(
        features=["bold", "italic", "link", "code"],
        template="blocks/callout.html", icon="openquote", label="Destaque",
    )
    table = MarkdownTableBlock()


class AboutStepBlock(blocks.StructBlock):
    label = blocks.CharBlock(label="Rótulo", help_text="Ex.: 01 · Formação")
    title = blocks.CharBlock(label="Título")
    text = blocks.TextBlock(label="Texto")

    class Meta:
        icon = "list-ol"
        label = "Etapa"


class SkillBlock(blocks.StructBlock):
    name = blocks.CharBlock(label="Nome")
    devicon = blocks.CharBlock(
        required=False, label="Classes do Devicon",
        help_text="Ex.: devicon-python-plain. Para dois logos, separe por espaço.",
    )
    svg_icon = blocks.ChoiceBlock(
        required=False, label="Ícone do kit (quando não houver Devicon)",
        choices=[("skill-db", "Banco de dados"), ("skill-cloud", "Nuvem"),
                 ("skill-code", "Código"), ("skill-term", "Terminal"),
                 ("skill-table", "Tabela"), ("skill-bars", "Gráfico de barras"),
                 ("skill-line", "Gráfico de linha"), ("skill-grid", "Grade"),
                 ("skill-cpu", "Processador"), ("skill-box", "Caixa"),
                 ("skill-branch", "Branch"), ("skill-wind", "Vento")],
    )


class SkillGroupBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Grupo", help_text="Ex.: Languages")
    skills = blocks.ListBlock(SkillBlock(), label="Skills")

    class Meta:
        icon = "group"
        label = "Grupo de skills"
