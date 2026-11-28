
import joblib
import pandas as pd

from functools import lru_cache
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.config import RISK_MODEL_PATH
from src.train import main as train_model


# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="EduTrack LMS - At-Risk Prediction API",
    description="API for predicting students who may be at risk.",
    version="2.1.0"
)


# --------------------------------------------------
# MODEL FEATURES
# --------------------------------------------------

FEATURES = [
    "lessons_completed",
    "avg_time_per_lesson_mins",
    "quiz_attempts",
    "streak_days"
]


# --------------------------------------------------
# REQUEST VALIDATION
# --------------------------------------------------

class PredictionRequest(BaseModel):

    lessons_completed: int = Field(..., ge=0)
    avg_time_per_lesson_mins: float = Field(..., ge=0)
    quiz_attempts: int = Field(..., ge=0)
    streak_days: int = Field(..., ge=0)


# --------------------------------------------------
# LOAD MODEL WITH CACHING
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_model():

    if not RISK_MODEL_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Risk model not trained. Run python -m src.train"
        )

    return joblib.load(RISK_MODEL_PATH)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_ready": RISK_MODEL_PATH.exists()
    }


# --------------------------------------------------
# STUDENT RISK PREDICTION
# --------------------------------------------------

@app.post("/predict")
def predict(request: PredictionRequest):

    try:

        model = get_model()

        features = pd.DataFrame(
            [[
                request.lessons_completed,
                request.avg_time_per_lesson_mins,
                request.quiz_attempts,
                request.streak_days
            ]],
            columns=FEATURES
        )

        prediction = int(model.predict(features)[0])

        probabilities = model.predict_proba(features)[0]

        risk_classes = list(model.classes_)

        if 1 not in risk_classes:
            raise ValueError(
                "The trained model does not contain the At-Risk class."
            )

        risk_index = risk_classes.index(1)

        risk_score = float(probabilities[risk_index])

        return {
            "prediction": prediction,
            "risk_label": (
                "At Risk" if prediction == 1 else "Not At Risk"
            ),
            "risk_probability": round(risk_score, 4)
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(exc)}"
        )


# --------------------------------------------------
# MODEL RETRAINING
# --------------------------------------------------

@app.post("/retrain")
def retrain():

    try:

        train_model()

        # Clear cached model so the newly trained model is loaded
        get_model.cache_clear()

        return {
            "status": "completed",
            "message": "At-risk prediction model retrained successfully."
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Model retraining failed: {str(exc)}"
        )
