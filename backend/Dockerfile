# Backend imajı. Build bağlamı repo kökü: docker build -f backend/Dockerfile .
FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

# Uygulama /app/backend altında; config.py repo kökünü /app olarak bulur
# (shared/examples ve runs/ oradan okunur).
WORKDIR /app/backend

# Önce yalnızca bağımlılıklar (katman cache'i için), sonra kaynak kod.
COPY backend/pyproject.toml backend/uv.lock backend/.python-version ./
RUN uv sync --frozen --no-dev --no-install-project

COPY backend/src ./src
RUN uv sync --frozen --no-dev

COPY shared /app/shared

# runs/ kalıcı volume olarak bağlanır.
RUN mkdir -p /app/runs
VOLUME ["/app/runs"]

EXPOSE 8000

# Tek süreç: iş kuyruğu bellekte tutulduğu için birden fazla worker kullanılmaz
# (bkz. docs/proje_a_sistem_tasarimi.md, Mimari kararlar 1).
CMD ["/app/backend/.venv/bin/uvicorn", "tutor.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
