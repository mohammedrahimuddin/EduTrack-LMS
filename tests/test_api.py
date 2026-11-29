import joblib
import pytest

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from fastapi.testclient import TestClient

from src.api import app, get_model

client = TestClient(app)


@pytest.fixture
def test_model(tmp_path, monkeypatch):
    model_path = tmp_path / "test_risk_model.joblib"

    features = [
        "lessons_completed",
        "avg_time_per_lesson_mins",
        "quiz_attempts",
        "streak_days",
    ]

    X = [
        [2, 45, 1, 0],
        [4, 40, 1, 1],
        [5, 35, 2, 1],
        [6, 30, 2, 2],
        [15, 20, 3, 5],
        [18, 15, 4, 7],
        [20, 12, 5, 10],
        [25, 10, 6, 14],
    ]

    y = [1, 1, 1, 1, 0, 0, 0, 0]

    model = RandomForestClassifier(
        n_estimators=10,
        random_state=42
    )

    model.fit(X, y)
    model.feature_names_in_ = features

    joblib.dump(model, model_path)

    monkeypatch.setattr(
        "src.api.RISK_MODEL_PATH",
        model_path
    )

    get_model.cache_clear()

    yield model_path

    get_model.cache_clear()


def test_health_endpoint(test_model):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_ready"] is True


def test_predict_endpoint(test_model):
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


def test_predict_invalid_input(test_model):
    payload = {
        "lessons_completed": -1,
        "avg_time_per_lesson_mins": 20,
        "quiz_attempts": 3,
        "streak_days": 5,
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
