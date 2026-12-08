from django.utils.translation import gettext_lazy as _

# Os slugs são os mesmos do filtro da página inicial (data-filter no protótipo).
PROJECT_CATEGORIES = [
    ("ml", _("Machine Learning")),
    ("analise", _("Análise de Dados")),
    ("eng", _("Engenharia de Dados")),
]

PROJECT_STATUS = [
    ("em_andamento", _("Em andamento")),
    ("concluido", _("Concluído")),
    ("em_breve", _("Em breve")),
    ("em_producao", _("Em produção")),
]
