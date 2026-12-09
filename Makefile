# Proje A — geliştirme komutları. Komutlar repo kökünden çalıştırılır.

.PHONY: help install schemas schemas-check test e2e lint format dev-backend dev-backend-mock dev-frontend services eval-mock eval-status eval-agent1

help:
	@echo "make install       backend ve frontend bağımlılıklarını kur"
	@echo "make schemas       Pydantic → JSON Schema → TypeScript tiplerini üret"
	@echo "make schemas-check üretilen şema ve tiplerin commit edilenle aynı olduğunu kontrol et"
	@echo "make test          backend ve frontend testleri"
	@echo "make e2e           tarayıcıda uçtan uca akış (iki sunucu çalışıyor olmalı)"
	@echo "make lint          ruff + TypeScript kontrolü"
	@echo "make format        ruff format"
	@echo "make dev-backend   FastAPI (http://localhost:8000)"
	@echo "make dev-backend-mock  FastAPI, API çağrısı yok: sahte LLM (çağrı başına 8 sn) ve sahte ses; çıktılar runs/mock"
	@echo "make dev-frontend  Vite (http://localhost:5173; ?autoplay=1&fast=1 örnek dersi hızlı oynatır)"
	@echo "make services      Postgres ve Redis (docker compose)"
	@echo "make eval-mock     değerlendirme üretiminin bütün adımları, API çağrısı yok; çıktılar runs/eval_mock"
	@echo "make eval-status   değerlendirme üretiminin durumu (runs/eval)"
	@echo "make eval-agent1   Agent 1 çıktılarının kodla ölçülen metrikleri (runs/eval → eval/agent1/scores.json)"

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

# Anahtarlar boşaltılır (.env'dekileri ortam değişkenleri ezer); her şey mock'a düşer.
dev-backend-mock:
	cd backend && GEMINI_API_KEY= OPENAI_API_KEY= EVREN_API_KEY= TTS_PROVIDER=mock \
		MOCK_LLM_DELAY_SECONDS=8 RUNS_DIR=$(CURDIR)/runs/mock \
		uv run uvicorn tutor.api.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

services:
	docker compose up -d

# Değerlendirme üretimi (docs/degerlendirme_plani.md). Gerçek üretim:
#   cd backend && uv run python -m tutor_eval.generate run --steps agent1 [--models ...]
eval-mock:
	rm -rf runs/eval_mock
	cd backend && GEMINI_API_KEY= OPENAI_API_KEY= EVREN_API_KEY= ANTHROPIC_API_KEY= LOCAL_BASE_URL= \
		MOCK_LLM_DELAY_SECONDS=0 uv run python -m tutor_eval.generate --out $(CURDIR)/runs/eval_mock \
		run --steps agent1 agent2 agent3 ton modb --allow-mock --concurrency 8

eval-status:
	cd backend && uv run python -m tutor_eval.generate status

eval-agent1:
	cd backend && uv run python -m tutor_eval.metrics.agent1 --write
