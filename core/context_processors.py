from django.utils.translation import gettext as _


def js_strings(request):
    """Textos usados pelo JavaScript, já traduzidos para o idioma ativo.

    O base.html entrega o dicionário ao JS com {{ js_strings|json_script:"i18n" }}.
    """
    return {
        "js_strings": {
            "openMenu": _("Abrir menu"),
            "closeMenu": _("Fechar menu"),
            "copy": _("Copiar"),
            "copied": _("Copiado!"),
            "viewOnGithub": _("Ver no GitHub"),
            "githubProfile": _("Perfil no GitHub"),
            "readArticle": _("Ler artigo completo"),
            "articleSoon": _("Artigo em breve"),
            "demo": _("Demo"),
            "formInvalid": _("Preencha nome, um e-mail válido e a mensagem."),
            "formSent": _("Mensagem enviada. Obrigado!"),
            "formOpeningMail": _("Abrindo seu app de e-mail…"),
            "formError": _("Não foi possível enviar agora. Tente pelo e-mail no rodapé."),
            "formSubjectPrefix": _("Contato pelo portfólio"),
        }
    }
