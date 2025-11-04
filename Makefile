.PHONY: help install dev test clean docker-up docker-down docker-logs migrate

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	cd backend && pip install -r requirements.txt

dev: ## Run development server
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test: ## Run tests
	cd backend && pytest

test-cov: ## Run tests with coverage
	cd backend && pytest --cov=app --cov-report=html --cov-report=term

clean: ## Clean temporary files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.db" -delete
	rm -rf backend/htmlcov
	rm -rf backend/.pytest_cache

docker-up: ## Start all Docker containers
	docker-compose up -d

docker-down: ## Stop all Docker containers
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-build: ## Build Docker images
	docker-compose build

migrate: ## Run database migrations
	cd backend && alembic upgrade head

migrate-create: ## Create a new migration (use MSG="migration message")
	cd backend && alembic revision --autogenerate -m "$(MSG)"

init-db: ## Initialize database with tables and test user
	cd backend && python scripts/init_db.py

celery: ## Run Celery worker
	cd backend && celery -A app.core.celery_app worker --loglevel=info

format: ## Format code with black
	cd backend && black app/

lint: ## Lint code with flake8
	cd backend && flake8 app/
