.PHONY: help install dev build test lint clean deploy

help:
	@echo "Voyager - Hyper-Personalized Trip Planner"
	@echo ""
	@echo "Available commands:"
	@echo "  make install      Install all dependencies"
	@echo "  make dev          Start development environment"
	@echo "  make build        Build production images"
	@echo "  make test         Run all tests"
	@echo "  make lint         Run linters"
	@echo "  make migrate      Run database migrations"
	@echo "  make clean        Clean up containers and volumes"
	@echo "  make deploy       Deploy to production"

install:
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements-dev.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

dev:
	docker-compose up --build

build:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

test:
	cd backend && pytest -v
	cd frontend && npm test

lint:
	cd backend && flake8 app tests && black --check app tests
	cd frontend && npm run lint && npm run type-check

migrate:
	cd backend && alembic upgrade head

clean:
	docker-compose down -v
	docker system prune -f

deploy:
	./scripts/deploy.sh