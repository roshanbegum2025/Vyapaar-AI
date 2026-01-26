# MandiAI Development Makefile

.PHONY: help install dev test clean build up down logs shell

# Default target
help:
	@echo "MandiAI Development Commands:"
	@echo "  install     Install dependencies"
	@echo "  dev         Start development environment"
	@echo "  test        Run tests"
	@echo "  test-pbt    Run property-based tests"
	@echo "  clean       Clean up temporary files"
	@echo "  build       Build Docker images"
	@echo "  up          Start all services"
	@echo "  down        Stop all services"
	@echo "  logs        View service logs"
	@echo "  shell       Open shell in API gateway container"
	@echo "  db-init     Initialize database"
	@echo "  db-migrate  Run database migrations"

# Install dependencies
install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

# Start development environment
dev:
	docker-compose up -d postgres redis influxdb
	@echo "Waiting for databases to start..."
	sleep 10
	@echo "Development databases are ready!"
	@echo "Run 'make up' to start all services"

# Run tests
test:
	pytest tests/ -v --tb=short

# Run property-based tests specifically
test-pbt:
	pytest tests/ -v --tb=short -m property

# Run tests with coverage
test-coverage:
	pytest tests/ --cov=services --cov=shared --cov-report=html --cov-report=term

# Clean up
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	rm -rf dist/
	rm -rf build/

# Build Docker images
build:
	docker-compose build

# Start all services
up:
	docker-compose up -d
	@echo "All services started!"
	@echo "API Gateway: http://localhost:8000"
	@echo "Voice Processing: http://localhost:8001"
	@echo "Translation: http://localhost:8002"
	@echo "Price Discovery: http://localhost:8003"

# Stop all services
down:
	docker-compose down

# View logs
logs:
	docker-compose logs -f

# View logs for specific service
logs-api:
	docker-compose logs -f api-gateway

logs-voice:
	docker-compose logs -f voice-processing

logs-db:
	docker-compose logs -f postgres

# Open shell in API gateway container
shell:
	docker-compose exec api-gateway /bin/bash

# Initialize database
db-init:
	docker-compose exec postgres psql -U mandi_user -d mandi_ai -f /docker-entrypoint-initdb.d/init.sql

# Database migrations (when implemented)
db-migrate:
	@echo "Database migrations not yet implemented"

# Check service health
health:
	@echo "Checking service health..."
	curl -s http://localhost:8000/health || echo "API Gateway: DOWN"
	curl -s http://localhost:8001/health || echo "Voice Processing: DOWN"
	curl -s http://localhost:8002/health || echo "Translation: DOWN"
	curl -s http://localhost:8003/health || echo "Price Discovery: DOWN"

# Format code
format:
	black services/ shared/ tests/
	isort services/ shared/ tests/

# Lint code
lint:
	flake8 services/ shared/ tests/
	mypy services/ shared/

# Security check
security:
	bandit -r services/ shared/

# Full quality check
quality: format lint security test

# Development setup
setup: install dev db-init
	@echo "Development environment setup complete!"
	@echo "Copy .env.example to .env and update with your configuration"
	@echo "Run 'make up' to start all services"

# Production build
prod-build:
	docker-compose -f docker-compose.prod.yml build

# Production deploy
prod-deploy:
	docker-compose -f docker-compose.prod.yml up -d