import os
import tempfile
import pytest

from app import app


@pytest.fixture()
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    app.config.update(TESTING=True, DATABASE=path, SECRET_KEY="test")

    from database.database import init_db
    init_db(path)

    with app.test_client() as c:
        yield c

    try:
        os.unlink(path)
    except PermissionError:
        pass


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Chatbot Assistant" in response.data


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_register_chat(client):
    client.post(
        "/register",
        data={
            "username": "test",
            "email": "test@example.com",
            "password": "password123"
        }
    )

    response = client.post(
        "/api/chat",
        json={"message": "What is Docker?"}
    )

    assert response.status_code == 200
    assert "response" in response.json
