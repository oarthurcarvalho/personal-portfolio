PYTHON   ?= .venv/bin/python
TAILWIND ?= ./bin/tailwindcss
CSS_IN   := assets/css/input.css
CSS_OUT  := static/css/site.css

.PHONY: dev css test exportar publicar

# Tailwind em --watch e runserver juntos; Ctrl+C encerra os dois
dev:
	@trap 'kill 0' INT TERM EXIT; \
	$(TAILWIND) -c tailwind.config.js -i $(CSS_IN) -o $(CSS_OUT) --watch & \
	$(PYTHON) manage.py runserver

# CSS minificado (o mesmo que o publicar.sh gera)
css:
	$(TAILWIND) -c tailwind.config.js -i $(CSS_IN) -o $(CSS_OUT) --minify

test:
	$(PYTHON) manage.py test

exportar:
	$(PYTHON) manage.py exportar_site --saida build

publicar:
	./publicar.sh
