"""Conversão de Markdown em blocos (core/markdown_import.py), sem banco de dados.

As imagens são trocadas por strings: load_image devolve "IMG:<src>".
"""
from django.test import SimpleTestCase

from core.markdown_import import convert, width_choice


def run(markdown):
    return convert(markdown, lambda src: f"IMG:{src}")


class ConvertTests(SimpleTestCase):
    def test_code_block(self):
        blocks, warnings = run("```py\nprint(1)\n```\n\n```cobol\nDISPLAY 'X'.\n```")
        self.assertEqual(blocks, [
            ("code", {"language": "python", "code": "print(1)"}),
            ("code", {"language": "plaintext", "code": "DISPLAY 'X'."}),
        ])
        self.assertIn("linguagem 'cobol' fora da lista: plaintext", warnings)

    def test_table_keeps_original_markdown(self):
        table = "| Modelo | MAPE |\n|---|--:|\n| XGBoost | 9,3% |"
        blocks, _ = run(f"Antes.\n\n{table}\n\nDepois.")
        self.assertEqual([b[0] for b in blocks], ["text", "table", "text"])
        self.assertEqual(blocks[1][1], {"markdown": table, "caption": ""})

    def test_blockquote_becomes_callout(self):
        blocks, _ = run("> **Nota:** cuidado com o vazamento.")
        self.assertEqual(blocks, [("callout", "<p><strong>Nota:</strong> cuidado com o vazamento.</p>")])

    def test_markdown_image_width_and_caption(self):
        blocks, _ = run('![Gráfico|60%](img/a.png "Figura 1")\n\n![Mapa|480](b.png)\n\n![Total](c.png)')
        self.assertEqual(blocks, [
            ("image", {"image": "IMG:img/a.png", "alt": "Gráfico", "caption": "Figura 1", "width": "50"}),
            ("image", {"image": "IMG:b.png", "alt": "Mapa", "caption": "", "width": "75"}),
            ("image", {"image": "IMG:c.png", "alt": "Total", "caption": "", "width": "100"}),
        ])

    def test_width_rules(self):
        cases = {"60%": "50", "61%": "75", "87%": "75", "88%": "100", "400": "50",
                 "401": "75", "600px": "75", "800": "100", "": "100"}
        for raw, expected in cases.items():
            with self.subTest(largura=raw):
                self.assertEqual(width_choice(raw), expected)

    def test_jekyll_html_image_with_caption(self):
        html = ('<p align="center">\n  <img src="../assets/x.png" alt="Arquitetura" width="600"/><br>\n'
                "  <em>Figura 3: A arquitetura &amp; o fluxo.</em>\n</p>")
        blocks, _ = run(html)
        self.assertEqual(blocks, [("image", {
            "image": "IMG:../assets/x.png", "alt": "Arquitetura",
            "caption": "Figura 3: A arquitetura & o fluxo.", "width": "75",
        })])

    def test_two_images_side_by_side(self):
        html = '<p>\n<img src="a.png" alt="Antes">\n<img src="b.png" alt="Depois">\n</p>'
        blocks, _ = run(html)
        self.assertEqual(blocks, [("image_pair", {
            "left": "IMG:a.png", "left_alt": "Antes",
            "right": "IMG:b.png", "right_alt": "Depois", "caption": "",
        })])

    def test_external_images_and_badges_are_skipped(self):
        md = ("[![GitHub](https://img.shields.io/badge/x)](https://github.com/x)\n\n"
              '<p align="center"><a href="https://x.com"><img src="https://img.shields.io/y"></a></p>\n\n'
              "Texto.")
        blocks, warnings = run(md)
        self.assertEqual(blocks, [("text", "<p>Texto.</p>")])
        self.assertIn("imagem externa pulada: https://img.shields.io/badge/x", warnings)
        self.assertIn("imagem externa pulada: https://img.shields.io/y", warnings)

    def test_comments_dropped_and_text_merged(self):
        md = "<!--\n  rascunho\n-->\n\n## Título\n\nUm *parágrafo*.\n\n- item\n- [x] feito"
        blocks, _ = run(md)
        self.assertEqual(len(blocks), 1)
        kind, html = blocks[0]
        self.assertEqual(kind, "text")
        self.assertNotIn("rascunho", html)
        self.assertIn("<h2>Título</h2>", html)
        self.assertIn("<em>parágrafo</em>", html)
        self.assertIn("checked", html)

    def test_leading_h1_dropped_others_become_h2(self):
        blocks, warnings = run("# Título do artigo\n\nTexto.\n\n# Outra seção\n\nMais.")
        html = blocks[0][1]
        self.assertNotIn("Título do artigo", html)
        self.assertIn("<h2>Outra seção</h2>", html)
        self.assertNotIn("<h1>", html)
        self.assertTrue(any("virou ##" in w for w in warnings))

    def test_trailing_rule_dropped(self):
        blocks, _ = run("Fim do texto.\n\n---\n")
        self.assertEqual(blocks, [("text", "<p>Fim do texto.</p>")])

    def test_image_without_alt_gets_fallback_and_warning(self):
        blocks, warnings = run('<img src="/assets/coleta-dados.jpg" width="600">')
        self.assertEqual(blocks[0][1]["alt"], "coleta dados")
        self.assertTrue(any("sem texto alternativo" in w for w in warnings))
