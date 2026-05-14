.PHONY: install-dev test example-api example-worker example-worker-reports
.PHONY: docker-up docker-down docker-logs

install-dev:
	python -m pip install -e ".[dev]"

test:
	python -m pytest

example-api:
	uvicorn examples.fastapi_celery.main:app --reload --port 8000

example-worker:
	celery -A examples.fastapi_celery.celery_app worker \
		--loglevel=info \
		-Q default

example-worker-reports:
	celery -A examples.fastapi_celery.celery_app worker \
		--loglevel=info \
		-Q reports

docker-up:
	docker compose up --build

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f api worker-default worker-reports redis
