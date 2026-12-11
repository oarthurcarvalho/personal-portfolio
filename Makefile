PYTHON   ?= .venv/bin/python
TAILWIND ?= ./bin/tailwindcss
CSS_IN   := assets/css/input.css
CSS_OUT  := static/css/site.css
PORTA    ?= 8000

# Silencia o aviso "caniuse-lite is outdated" do binário standalone
export BROWSERSLIST_IGNORE_OLD_DATA := 1

.PHONY: dev css mensagens traducoes test exportar publicar

# Tailwind em watch e runserver juntos; Ctrl+C encerra os dois.
# --watch=always: em segundo plano o stdin fica fechado, e o --watch comum
# sairia na hora. O trap encerra só o Tailwind quando o runserver termina.
# Outra porta: make dev PORTA=8001
dev: mensagens
	@$(TAILWIND) -c tailwind.config.js -i $(CSS_IN) -o $(CSS_OUT) --watch=always & TW=$$!; \
	trap 'kill $$TW 2>/dev/null' INT TERM EXIT; \
	$(PYTHON) manage.py runserver $(PORTA)

# CSS minificado (o mesmo que o publicar.sh gera)
css:
	$(TAILWIND) -c tailwind.config.js -i $(CSS_IN) -o $(CSS_OUT) --minify

# Pastas que o makemessages e o compilemessages não devem varrer
I18N_IGNORE := --ignore=.venv --ignore=build --ignore=design --ignore=claude

# Compila locale/en/LC_MESSAGES/django.po em .mo (o .mo fica fora do Git)
mensagens:
	$(PYTHON) manage.py compilemessages $(I18N_IGNORE) -v 0

# Atualiza o .po com os textos novos dos templates e do Python.
# Depois, traduza as linhas com msgstr "" e rode make mensagens.
traducoes:
	$(PYTHON) manage.py makemessages -l en $(I18N_IGNORE)

test: mensagens
	$(PYTHON) manage.py test

exportar: css mensagens
	$(PYTHON) manage.py exportar_site --saida build

publicar:
	./publicar.sh
