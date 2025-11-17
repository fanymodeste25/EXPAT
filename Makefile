.PHONY: help build up down restart logs migrate makemigrations createsuperuser shell test

help:
	@echo "Available commands:"
	@echo "  make build             - Build Docker containers"
	@echo "  make up                - Start all services (production)"
	@echo "  make dev               - Start all services (development)"
	@echo "  make down              - Stop all services"
	@echo "  make restart           - Restart all services"
	@echo "  make logs              - View logs"
	@echo "  make migrate           - Run database migrations"
	@echo "  make makemigrations    - Create new migrations"
	@echo "  make createsuperuser   - Create Django superuser"
	@echo "  make shell             - Open Django shell"
	@echo "  make test              - Run tests"
	@echo "  make install           - Install dependencies"

build:
	docker-compose build

up:
	docker-compose up -d

dev:
	docker-compose -f docker-compose.dev.yml up

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

migrate:
	docker-compose exec backend python manage.py migrate

makemigrations:
	docker-compose exec backend python manage.py makemigrations

createsuperuser:
	docker-compose exec backend python manage.py createsuperuser

shell:
	docker-compose exec backend python manage.py shell

test:
	docker-compose exec backend pytest

install:
	pip install -r requirements.txt
	cd frontend && npm install

# Development shortcuts
dev-backend:
	python manage.py runserver

dev-celery:
	celery -A config worker -l info

dev-beat:
	celery -A config beat -l info

dev-frontend:
	cd frontend && npm run dev
