from app.main import health


def test_health_endpoint() -> None:
    response = health()
    assert response["status"] == "healthy"
    assert response["service"] == "NewsSentinel NLP"
