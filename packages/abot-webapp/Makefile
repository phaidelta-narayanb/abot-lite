.PHONY: dev-api dev-ui dev test lint format clean install check docker-dev docker-down docker-clean docker-logs-api docker-logs-ui

# Development
dev-api:
	uvicorn src.abot_webapp.api.main:app --reload --host 127.0.0.1 --port 8000

dev-ui:
	python -m streamlit run src/abot_webapp/ui/app.py --server.port 8501

dev: dev-api  # Default to API

# Testing & Quality
test:
	python -m pytest tests/ -v

test-cov:
	pytest tests/ --cov=src/abot_webapp --cov-report=html

lint:
	ruff check src/ tests/
	mypy src/

format:
	ruff format src/ tests/

check: format lint test

# Setup
install:
	uv sync
	# mkdir -p logs uploads

clean:
	rm -rf logs/*.log
	rm -rf uploads/*       # Clear uploads too
	rm -rf .pytest_cache
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete

# Docker
docker-dev:
	docker-compose up --build

docker-down:
	docker-compose down

docker-clean:
	docker-compose down -v --remove-orphans
	docker system prune -f

docker-logs-api:
	docker-compose logs -f api

docker-logs-ui:
	docker-compose logs -f ui
