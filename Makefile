.PHONY: up down logs backend-test backend-alembic-current backend-alembic-revision backend-alembic-upgrade

up:
	docker compose up --build

down:
	docker compose down -v

logs:
	docker compose logs -f

backend-test:
	docker compose run --rm backend pytest

backend-alembic-current:
	docker compose run --rm backend alembic current

backend-alembic-revision:
	docker compose run --rm backend alembic revision --autogenerate -m "init"

backend-alembic-upgrade:
	docker compose run --rm backend alembic upgrade head
