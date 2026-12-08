PYTHON   ?= .venv/bin/python
TAILWIND ?= ./bin/tailwindcss
CSS_IN   := assets/css/input.css
CSS_OUT  := static/css/site.css
PORTA    ?= 8000

# Silencia o aviso "caniuse-lite is outdated" do binário standalone
export BROWSERSLIST_IGNORE_OLD_DATA := 1

.PHONY: dev css test exportar publicar

# Tailwind em watch e runserver juntos; Ctrl+C encerra os dois.
# --watch=always: em segundo plano o stdin fica fechado, e o --watch comum
# sairia na hora. O trap encerra só o Tailwind quando o runserver termina.
# Outra porta: make dev PORTA=8001
dev:
	@$(TAILWIND) -c tailwind.config.js -i $(CSS_IN) -o $(CSS_OUT) --watch=always & TW=$$!; \
	trap 'kill $$TW 2>/dev/null' INT TERM EXIT; \
	$(PYTHON) manage.py runserver $(PORTA)

# CSS minificado (o mesmo que o publicar.sh gera)
css:
	$(TAILWIND) -c tailwind.config.js -i $(CSS_IN) -o $(CSS_OUT) --minify

test:
	$(PYTHON) manage.py test

exportar: css
	$(PYTHON) manage.py exportar_site --saida build

publicar:
	./publicar.sh
