FROM python:3.14.3-slim

# ── Create non-root user ───────────────────────────────────────────────────────
RUN adduser --disabled-password --gecos "" appuser

# ── Install uv ────────────────────────────────────────────────────────────────
RUN pip install uv

# ── Dependencies ──────────────────────────────────────────────────────────────
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv pip install --system -r pyproject.toml

# ── Application code ──────────────────────────────────────────────────────────
COPY --chown=appuser:appuser services/worker/ ./services/worker/

# ── Runtime ───────────────────────────────────────────────────────────────────
USER appuser
CMD ["python", "-m", "services.worker.main"]
