from django.utils.translation import gettext as _


def js_strings(request):
    """Textos usados pelo JavaScript, já traduzidos para o idioma ativo.

    O base.html entrega o dicionário ao JS com {{ js_strings|json_script:"i18n" }}.
    A lista completa entra na Fase 8.
    """
    return {
        "js_strings": {
            "openMenu": _("Abrir menu"),
            "closeMenu": _("Fechar menu"),
        }
    }
