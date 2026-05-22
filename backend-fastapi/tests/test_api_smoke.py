from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_news_endpoint() -> None:
    response = client.get("/news")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
