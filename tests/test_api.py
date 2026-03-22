import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient

from services.api.main import app


def test_get_messages_empty():
    client = TestClient(app)
    response = client.get("/messages")
    assert response.status_code == 200
    assert response.json() == {"messages": []}


def test_post_message():
    client = TestClient(app)
    response = client.post("/messages", json={"content": "Hello world"})
    assert response.status_code == 200
    assert response.json() == {"message": "Message added"}


def test_get_messages_after_post():
    client = TestClient(app)
    client.post("/messages", json={"content": "Test message"})
    response = client.get("/messages")
    assert response.status_code == 200
    assert "Test message" in response.json()["messages"]


def test_post_message_validation_error():
    client = TestClient(app)
    response = client.post("/messages", json={})
    assert response.status_code == 422
