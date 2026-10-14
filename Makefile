# Proje A — geliştirme komutları. Komutlar repo kökünden çalıştırılır.

.PHONY: help install schemas schemas-check test e2e lint format dev-backend dev-frontend services

help:
	@echo "make install       backend ve frontend bağımlılıklarını kur"
	@echo "make schemas       Pydantic → JSON Schema → TypeScript tiplerini üret"
	@echo "make schemas-check üretilen şema ve tiplerin commit edilenle aynı olduğunu kontrol et"
	@echo "make test          backend ve frontend testleri"
	@echo "make e2e           tarayıcıda uçtan uca akış (iki sunucu çalışıyor olmalı)"
	@echo "make lint          ruff + TypeScript kontrolü"
	@echo "make format        ruff format"
	@echo "make dev-backend   FastAPI (http://localhost:8000)"
	@echo "make dev-frontend  Vite (http://localhost:5173; ?autoplay=1&fast=1 örnek dersi hızlı oynatır)"
	@echo "make services      Postgres ve Redis (docker compose)"

install:
	cd backend && uv sync
	cd frontend && npm install

schemas:
	cd backend && uv run python -m tutor.schemas.export
	cd frontend && npm run gen:types

schemas-check: schemas
	git diff --exit-code -- shared/json-schema frontend/src/types/generated

test:
	cd backend && uv run pytest -q
	cd frontend && npm test

e2e:
	cd frontend && npm run e2e

lint:
	cd backend && uv run ruff check src tests scripts && uv run ruff format --check src tests scripts
	cd frontend && npm run typecheck

format:
	cd backend && uv run ruff format src tests scripts

dev-backend:
	cd backend && uv run uvicorn tutor.api.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

services:
	docker compose up -d
