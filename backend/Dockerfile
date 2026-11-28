FROM ghcr.io/astral-sh/uv:0.11.1 AS uv
FROM python:3.12-slim AS deps
WORKDIR /app
COPY --from=uv /uv /bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-build --no-cache

FROM deps AS tests
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN uv sync --locked --no-build --no-cache
COPY alembic.ini ./
COPY migrations migrations
COPY app app
COPY tests tests
USER 10001:10001
CMD ["pytest", "-q", "-p", "no:cacheprovider"]

FROM python:3.12-slim
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY --from=deps /app/.venv /app/.venv
COPY alembic.ini ./
COPY migrations migrations
COPY app app
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-proxy-headers"]
