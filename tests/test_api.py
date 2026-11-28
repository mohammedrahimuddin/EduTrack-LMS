
from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_ready"] is True


def test_predict_endpoint():
    payload = {
        "lessons_completed": 15,
        "avg_time_per_lesson_mins": 20,
        "quiz_attempts": 3,
        "streak_days": 5,
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["prediction"] in [0, 1]
    assert result["risk_label"] in ["At Risk", "Not At Risk"]
    assert 0 <= result["risk_probability"] <= 1


def test_predict_invalid_input():
    payload = {
        "lessons_completed": -1,
        "avg_time_per_lesson_mins": 20,
        "quiz_attempts": 3,
        "streak_days": 5,
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
