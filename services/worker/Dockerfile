FROM Python:3.14-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

RUN adduser --disabled-password --gecos "" appuser
COPY --chown=appuser:appuser services/worker/ ./services/worker/

USER appuser

# No EXPOSE needed - worker only makes outbound calls

CMD ["python", "-m", "services.worker.main"]
