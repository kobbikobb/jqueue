# JQueue

A FastAPI-based job queue service.

**Version:** 0.1.0

## Prerequisites

- Python 3.14+
- [uv](https://github.com/astral-sh/uv) package manager
- Docker (for containerized deployment)

## Local Development

Install dependencies and run the development server:

```bash
uv sync
uv run python -m uvicorn services.api.main:app --reload
```

The API will be available at http://127.0.0.1:8000

## Docker

Build the production image:

```bash
sudo docker build -t jqueue .
```

Run the container:

```bash
sudo docker run -d -p 8000:8000 --name jqueue jqueue
```

The API will be available at http://localhost:8000

To stop:

```bash
sudo docker stop jqueue && sudo docker rm jqueue
```

## API Endpoints

- `GET /messages` - Get all messages
- `POST /messages` - Add a message (body: `{"content": "string"}`)
- `/docs` - OpenAPI/Swagger documentation

### Example Requests

```bash
# Get all messages
curl http://localhost:8000/messages

# Add a message
curl -X POST http://localhost:8000/messages \
  -H "Content-Type: application/json" \
  -d '{"content": "Hello World"}'
```

## Useful

To fix, rebuild the image:
```
docker-compose build --no-cache worker
docker-compose up -d worker
```

Or use:
```
docker-compose up -d --build worker
```
