# Model Card – EduTrack LMS

## 1. Project Overview

EduTrack LMS is an AI-powered student learning support project.

The implemented machine learning component predicts whether a student may be at risk based on learning activity features.

**Implemented scope:** Student At-Risk Prediction using Random Forest Classification.

The current implementation does not establish that personalized learning recommendations improve student outcomes.

## 2. Intended Use

The model is intended to provide an additional decision-support signal to educators and academic support teams.

Predictions should be reviewed alongside student progress and individual circumstances.

The model must not be used as the sole basis for grading, admission, academic progression, disciplinary action, or other high-impact decisions.

## 3. Dataset Information

**Training dataset:** Official student performance dataset.

**Training records:** 1,000

**Training and validation split:**
- Training records: 800
- Validation records: 200
- Independent test records: 50

**Target variable:** `label_at_risk`

**Target distribution:**
- Not At Risk (0): 850
- At Risk (1): 150

The training dataset contains a class imbalance, with 85% Not At Risk and 15% At Risk records.

The independent test dataset contains 50 records and has a different class distribution.

## 4. Model Architecture

**Algorithm:** Random Forest Classifier

**Selected configuration:** RF_Config_2

| Hyperparameter | Value |
|---|---:|
| n_estimators | 300 |
| max_depth | 8 |
| min_samples_leaf | 3 |
| class_weight | balanced |
| random_state | 42 |

**Experiment tracking:** MLflow 3.18.0

The selected model was chosen based on validation F1-score.

## 5. Input Features

The model uses four input features:

1. `lessons_completed`
2. `avg_time_per_lesson_mins`
3. `quiz_attempts`
4. `streak_days`

**Target:** `label_at_risk`

## 6. Model Evaluation

### Validation Results

RF_Config_2 was evaluated on 200 validation records.

| Metric | Result |
|---|---:|
| Accuracy | 70.50% |
| Precision | 19.15% |
| Recall | 30.00% |
| F1-score | 23.38% |

### Independent Test Results

The selected model was evaluated on 50 independent test cases.

| Metric | Result |
|---|---:|
| Accuracy | 52.00% |
| Precision | 80.00% |
| Recall | 26.67% |
| F1-score | 40.00% |

### Confusion Matrix

| Actual / Predicted | Not At Risk | At Risk |
|---|---:|---:|
| Not At Risk | 18 | 2 |
| At Risk | 22 | 8 |

The model correctly identified 8 of 30 actual at-risk students and missed 22.

Although precision is 80%, recall is low. Therefore, the model should not be considered reliable for identifying all at-risk students.

## 7. Data Analysis and Potential Target Leakage

Analysis of the official dataset found:

- Post-test scores are strongly associated with the at-risk label.
- All 775 students with post-test scores above 50 are labelled Not At Risk.
- Among 225 students with post-test scores of 50 or below, 150 are At Risk and 75 are Not At Risk.
- Learning activity features show relatively small differences between the two label groups.
- The exact rule used to generate the target labels is unknown.

Score improvement is calculated as:

`score_improvement = post_test_score - pre_test_score`

Using post-test scores or score improvement for prediction may introduce target leakage if these values were used to generate the original labels.

The current four-feature model does not use pre-test scores, post-test scores, or score improvement.

## 8. Bias and Fairness Audit

### Available evidence

The training dataset has an imbalanced target distribution:

- Not At Risk: 850 records (85%)
- At Risk: 150 records (15%)

The independent test dataset also has a different class distribution:

- Not At Risk: 20 records
- At Risk: 30 records

The independent test results show substantially lower recall for the At Risk class.

### Fairness limitations

The available evaluation does not establish demographic fairness.

No verified subgroup fairness results are available for demographic attributes such as age, gender, disability, or socioeconomic background.

Therefore, demographic bias cannot be ruled out or confirmed using the current evidence.

### Recommended fairness checks

- Evaluate performance across relevant student groups when appropriate and ethically collected data is available.
- Compare false-negative and false-positive rates across groups.
- Review data quality and label-generation practices.
- Investigate whether learning activity features disadvantage particular student groups.
- Keep educators involved in decisions based on predictions.

## 9. Known Limitations

- Independent test accuracy is 52%.
- At-risk recall is only 26.67%.
- The model missed 22 out of 30 actual at-risk students in the independent test.
- The independent test dataset contains only 50 records.
- Training and independent test class distributions differ.
- The original target-label generation process is unknown.
- Potential target leakage exists in score-related variables.
- Engagement data matches only a small proportion of student-subject records.
- Missing engagement matches must not automatically be interpreted as zero engagement.
- Offline evaluation does not demonstrate actual improvement in student learning.

## 10. Human Oversight and Responsible Use

Predictions are decision-support signals, not final judgments about students.

Educators should verify student progress and consider additional context before taking action.

The model must not independently determine grades, admission, academic progression, or disciplinary decisions.

Students should not be labelled negatively solely because of a model prediction.

## 11. Deployment and Monitoring

The model is served through a FastAPI application.

Available endpoints:

- `GET /health` – API and model health check.
- `POST /predict` – Student at-risk prediction.
- `POST /retrain` – Model retraining.

The API uses in-memory model caching to avoid repeatedly loading the model from disk.

Monitoring should include:

- Accuracy, precision, recall, and F1-score.
- Confusion matrix and false-negative rate.
- Input data quality and missing values.
- Changes in data and prediction distributions.
- Performance across relevant groups when suitable data is available.

The current local load test processed 50 concurrent requests with zero failures. Average latency was 5296.81 ms and throughput was 8.07 requests per second.

These are local development measurements, not production performance guarantees.

## 12. Future Improvements

- Investigate the original target-label generation process.
- Improve recall for the At Risk class.
- Evaluate additional model configurations.
- Review class imbalance and decision thresholds.
- Improve engagement-data coverage.
- Conduct demographic fairness evaluation when appropriate data is available.
- Perform real-world evaluation before claiming improvements in student learning.

## 13. Model Artifacts and Reproducibility

Key project artifacts:

- `artifacts/risk_model.joblib`
- `artifacts/risk_metrics.json`
- `artifacts/risk_training_summary.json`
- `artifacts/experiment_comparison.json`

Experiment tracking was performed using MLflow.

