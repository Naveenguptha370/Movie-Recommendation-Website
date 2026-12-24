.PHONY: run test lint migrate seed audit docker-build

run:
	python app.py

test:
	python -m pytest -q

lint:
	python -m compileall -q app.py blueprints cache cli ml models security services

migrate:
	python -m flask --app app db upgrade

seed:
	python -m flask --app app seed-catalog

audit:
	python -m flask --app app quality-audit

docker-build:
	docker build -t cinematch:latest .
