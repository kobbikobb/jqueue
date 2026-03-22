FROM python:3.14-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

RUN adduser --disabled-password --gecos "" appuser
COPY --chown=appuser:appuser services/api/ ./services/api/

USER appuser

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "services.api.main:app", "--host", "0.0.0.0"]
