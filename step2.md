# Step 2: Implementing a Worker with Docker Compose

## Overview

In this step, you will:
1. Create a worker service that runs every minute
2. The worker will POST a message to your API
3. Run everything with Docker Compose

---

## What is the Schedule Library?

The `schedule` library is a pure Python job scheduling library. It lets you schedule Python functions to run periodically using a simple, human-friendly syntax.

**Official Documentation:** https://schedule.readthedocs.io/

---

## Project Structure

After this step, your project will look like:

```
JQueue/
├── docker-compose.yml     # Orchestrates all services
├── Dockerfile.api         # API image
├── Dockerfile.worker      # Worker image (new)
├── pyproject.toml         # Dependencies (add schedule)
├── services/
│   ├── api/
│   │   └── main.py        # Your existing FastAPI app
│   └── worker/
│       └── main.py        # New: Worker that posts to API
```

---

## Step 1: Add the Schedule Library

Add `schedule` to your dependencies in `pyproject.toml`:

```toml
[project]
name = "jqueue"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.14"
dependencies = [
    "fastapi>=0.135.1",
    "redis>=7.3.0",
    "rq>=2.7.0",
    "uvicorn>=0.41.0",
    "schedule>=1.2.0",      # NEW: Add this line
    "httpx>=0.28.0",        # NEW: For making HTTP requests
]
```

---

## Step 2: Create the Worker Code

Create a new file `services/worker/main.py`:

```python
import schedule
import time
import httpx
import os
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

API_URL = os.getenv("API_URL", "http://api:8000/messages")


def post_message_to_api():
    """Job that runs every minute - posts a message to the API."""
    message = f"Worker heartbeat at {time.strftime('%Y-%m-%d %H:%M:%S')}"
    
    try:
        response = httpx.post(
            API_URL,
            json={"content": message},
            timeout=10.0
        )
        response.raise_for_status()
        logger.info(f"Successfully posted: {message}")
        logger.info(f"API Response: {response.json()}")
    except httpx.RequestError as e:
        logger.error(f"Failed to reach API: {e}")
    except httpx.HTTPStatusError as e:
        logger.error(f"API returned error: {e.response.status_code} - {e.response.text}")


def run_scheduler():
    """Run the scheduler loop."""
    schedule.every(1).minutes.do(post_message_to_api)
    
    logger.info("Worker started. Schedule: every 1 minute")
    logger.info(f"Target API: {API_URL}")
    
    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    run_scheduler()
```

**Key concepts:**
- `schedule.every(1).minutes.do(func)` - schedules a job to run every minute
- `schedule.run_pending()` - checks and runs any due jobs
- `httpx` - async-capable HTTP client (synchronous version shown here)
- `os.getenv()` - reads environment variable with fallback default

---

## Step 3: Create the Worker Dockerfile

Create a new file `Dockerfile.worker`:

```dockerfile
FROM python:3.14-slim

WORKDIR /app

RUN pip install uv

COPY pyproject.toml uv.lock ./
RUN uv venv .venv && \
    . .venv/bin/activate && \
    uv sync --frozen --no-dev

RUN adduser --disabled-password --gecos "" appuser

COPY --chown=appuser:appuser services/worker/ ./services/worker/

USER appuser

# No EXPOSE needed - worker only makes outbound requests

# Run the worker
CMD [".venv/bin/python", "-m", "services.worker.main"]
```

**Key differences from API Dockerfile:**
- No `EXPOSE` (worker doesn't listen on ports)
- Different `CMD` to run the worker module
- Uses same Python environment as API

---

## Step 4: Update Docker Compose

Update `docker-compose.yml` to configure the worker service:

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/messages')"]
      interval: 30s
      timeout: 3s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  worker:
    build:
      context: .
      dockerfile: Dockerfile.worker
    environment:
      - API_URL=http://api:8000/messages
    depends_on:
      api:
        condition: service_healthy
```

**Key points:**

1. **Service name as hostname:** Inside Docker, containers communicate using service names. So `http://api:8000/messages` works because `api` is the service name.

2. **`depends_on` with health check:** The worker waits for the API to be healthy before starting. This prevents the worker from failing to connect at startup.

3. **`API_URL` environment variable:** Allows the worker to know where to send requests.

---

## Step 5: Understanding Docker Networking

Docker Compose automatically creates a network for your services. Here's how communication works:

```
┌─────────────────────────────────────────────────────┐
│              Docker Network (default)                │
│                                                     │
│   ┌─────────────┐      ┌─────────────┐              │
│   │    API      │      │   Worker    │              │
│   │  Container  │      │  Container  │              │
│   │             │      │             │              │
│   │ :8000       │◄─────│  posts to   │              │
│   │ (listening) │      │  api:8000   │              │
│   └─────────────┘      └─────────────┘              │
│                                                     │
│   ┌─────────────┐                                   │
│   │   Redis     │                                   │
│   │  Container  │                                   │
│   │   :6379     │                                   │
│   └─────────────┘                                   │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**Important Docker networking rule:**
- Inside containers: use service names (`api`, `redis`)
- From host machine: use localhost with port mappings (`localhost:8000`)

---

## Step 6: Run Everything

First, rebuild with the new worker:

```bash
docker compose build worker
```

Start all services:

```bash
docker compose up
```

Or run in detached mode:

```bash
docker compose up -d
```

---

## Step 7: Verify It's Working

### Check running containers:
```bash
docker compose ps
```

### View worker logs:
```bash
docker compose logs worker
```

You should see output like:
```
Attaching to jqueue-worker-1
worker-1  | 2026-03-21 10:00:01,234 - INFO - Worker started. Schedule: every 1 minute
worker-1  | 2026-03-21 10:00:01,235 - INFO - Target API: http://api:8000/messages
worker-1  | 2026-03-21 10:01:01,100 - INFO - Successfully posted: Worker heartbeat at 2026-03-21 10:01:01
worker-1  | 2026-03-21 10:01:01,101 - INFO - API Response: {'message': 'Message added'}
```

### Check the API:
```bash
curl http://localhost:8000/messages
```

You should see the messages posted by the worker.

---

## Learning Concepts

### 1. Multi-container Communication
- Services in Docker Compose share a network
- Use service names as hostnames
- Port mappings only apply for external access

### 2. Health Checks
- `healthcheck` tells Docker when a service is ready
- `depends_on` with `condition: service_healthy` waits for readiness
- Without this, the worker might try to connect before the API is ready

### 3. Environment Variables
- `environment:` section passes vars to containers
- Inside containers, use `os.getenv()` to read them
- This makes your code portable (works locally and in Docker)

### 4. Process in Container
- Each container should run one main process
- The worker runs `schedule` in an infinite loop
- The API runs `uvicorn` in an infinite loop

---

## Common Issues and Solutions

### "Connection refused" errors
- **Cause:** Worker starts before API is ready
- **Fix:** Use `depends_on` with health check condition

### "Name or service not known"
- **Cause:** Using `localhost` inside containers
- **Fix:** Use service name (e.g., `http://api:8000`)

### Worker container exits immediately
- **Cause:** Application crashed or infinite loop missing
- **Fix:** Check logs with `docker compose logs worker`

---

## Relevant Documentation Links

### Docker
- **Docker Compose overview:** https://docs.docker.com/compose/
- **Networking in Compose:** https://docs.docker.com/compose/networking/
- **Health checks:** https://docs.docker.com/compose/compose-file/#healthcheck

### Schedule Library
- **PyPI page:** https://pypi.org/project/schedule/
- **Documentation:** https://schedule.readthedocs.io/
- **GitHub examples:** https://github.com/dbader/schedule

### HTTP Client (httpx)
- **Documentation:** https://www.python-httpx.org/
- **Async vs sync:** https://www.python-httpx.org/async/

---

## Next Steps

After this works, you can:
1. Add more scheduled jobs (different intervals)
2. Connect to Redis for actual queue processing
3. Add error handling and retries
4. Implement graceful shutdown
5. Add logging to files for debugging

---

## Quick Reference Commands

```bash
# Start everything
docker compose up -d

# View logs
docker compose logs -f worker

# Stop everything
docker compose down

# Rebuild after code changes
docker compose build worker && docker compose up -d

# Execute command in running container
docker compose exec worker python -c "import schedule; print(schedule.jobs)"
```

---

## Summary

You now have:
- A FastAPI API running in a container
- A Redis instance for future queue functionality
- A worker that runs every minute and posts to the API
- All orchestrated with Docker Compose

This pattern scales well - you can add more workers, more APIs, or connect to databases while maintaining clean separation of concerns.
