FROM python:3.14.3-slim

# ── System setup ──────────────────────────────────────────────────────────────
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# ── Install uv ────────────────────────────────────────────────────────────────
RUN pip install uv

# ── Create non-root user early ────────────────────────────────────────────────
RUN adduser --disabled-password --gecos "" appuser

# ── Dependencies ──────────────────────────────────────────────────────────────
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv pip install --system -r pyproject.toml

# ── Application code ──────────────────────────────────────────────────────────
COPY --chown=appuser:appuser services/api/ ./services/api/

# ── Runtime ───────────────────────────────────────────────────────────────────
USER appuser
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "services.api.main:app", "--host", "0.0.0.0"]
