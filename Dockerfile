FROM python:3.14-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./
RUN uv venv .venv && \
    . .venv/bin/activate && \
    uv sync --frozen --no-dev

RUN adduser --disabled-password --gecos "" appuser

COPY --chown=appuser:appuser services/ ./services/

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/messages')"

CMD [".venv/bin/python", "-m", "uvicorn", "services.api.main:app", "--host", "0.0.0.0", "--workers", "4"]
