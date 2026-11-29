# EduTrack LMS – Deployment Guide

## 1. Project Overview

EduTrack LMS provides a machine learning-based student at-risk prediction system using a Random Forest Classifier.

The application includes:
- Trained machine learning model
- FastAPI prediction service
- Streamlit dashboard
- Model retraining endpoint

## 2. System Requirements

- Windows 10 or later
- Python 3.11 or compatible Python version
- Git
- Internet connection for installing dependencies

## 3. Clone the Repository

Clone the repository using:

git clone https://github.com/mohammedrahimuddin/EduTrack-LMS.git

cd EduTrack-LMS

## 4. Install Dependencies

Create and activate a virtual environment:

python -m venv venv
.\venv\Scripts\Activate.ps1

Install project dependencies:

pip install -r requirements.txt

## 5. Start the FastAPI Server

python -m uvicorn src.api:app --host 127.0.0.1 --port 8000

Open API documentation:

http://127.0.0.1:8000/docs

Health endpoint:

http://127.0.0.1:8000/health

## 6. Run the Streamlit Dashboard

Open another terminal in the project directory and run:

streamlit run app/streamlit_app.py

## 7. Run Tests

python -m pytest -v

## 8. Run Load Testing

python -m tests.load_test

## 9. API Endpoints

- GET /health – Checks API and model status.
- POST /predict – Predicts student at-risk status.
- POST /retrain – Retrains the model.

## 10. Deployment Considerations

- Protect student information and sensitive data.
- Add authentication before public deployment.
- Monitor model performance regularly.
- Evaluate fairness across relevant student groups.
- Do not use predictions as the sole basis for academic decisions.

## 11. Project Artifacts

- artifacts/risk_model.joblib
- artifacts/risk_metrics.json
- artifacts/risk_training_summary.json
- artifacts/load_test_results.json

## 12. Conclusion

This guide describes the local setup, API execution, dashboard launch, testing, and deployment considerations for EduTrack LMS.
