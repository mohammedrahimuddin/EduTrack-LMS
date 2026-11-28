# Week 6 – Core Model and Experimentation Report

## 1. Project Overview

**Project:** EduTrack LMS – Adaptive Learning Path Recommendation System

**Experiment Domain:** Student At-Risk Prediction

**Primary Model:** Random Forest Classifier

**Experiment Tracking:** MLflow 3.18.0

The objective of this experiment was to train and compare multiple Random Forest hyperparameter configurations, track experiments using MLflow, and identify the best-performing configuration based on validation F1-score.

## 2. Dataset and Features

The experiments used the processed student risk dataset.

**Input Features:**
- lessons_completed
- avg_time_per_lesson_mins
- quiz_attempts
- streak_days

**Target Variable:** `label_at_risk`

The training dataset was divided into:
- Training set: 80%
- Validation set: 20%

The split used stratified sampling with random_state=42. An independent dataset containing 50 test cases was reserved for final evaluation.

## 3. Experimental Methodology

Two Random Forest configurations were trained using the same training and validation split.

| Hyperparameter | RF_Config_1 | RF_Config_2 |
|---|---:|---:|
| n_estimators | 100 | 300 |
| max_depth | 5 | 8 |
| min_samples_leaf | 3 | 3 |
| class_weight | balanced | balanced |
| random_state | 42 | 42 |

MLflow was used to record model parameters, validation metrics, and trained model artifacts.

## 4. Experiment Tracking

**MLflow Experiment:** EduTrack_LMS_RandomForest_Experiments

**MLflow Run IDs:**

- RF_Config_1: `cf40d8fc061541e791c2b7ed2d0369d9`
- RF_Config_2: `a902bbd00ce8432a828440a35687284c`

Both successful runs were recorded in MLflow and compared using its experiment comparison interface.

## 5. Validation Results

| Evaluation Metric | RF_Config_1 | RF_Config_2 |
|---|---:|---:|
| Accuracy | 0.6650 | 0.7050 |
| Precision | 0.1509 | 0.1915 |
| Recall | 0.2667 | 0.3000 |
| F1-score | 0.1928 | 0.2338 |

RF_Config_2 achieved the highest validation F1-score of 0.2338 and was selected as the best configuration.

## 6. Final Independent Test Evaluation

The selected configuration was evaluated on 50 independent test cases.

| Metric | Final Result |
|---|---:|
| Accuracy | 0.5200 |
| Precision | 0.8000 |
| Recall | 0.2667 |
| F1-score | 0.4000 |

**Confusion Matrix:**

| | Predicted Not At Risk | Predicted At Risk |
|---|---:|---:|
| Actual Not At Risk | 18 | 2 |
| Actual At Risk | 22 | 8 |

The model correctly identified 8 of the 30 actual at-risk cases. It missed 22 at-risk cases, indicating that further improvements in recall are necessary.

## 7. Generated Artifacts

The following experiment outputs were generated:

- `artifacts/risk_model.joblib`
- `artifacts/risk_metrics.json`
- `artifacts/risk_training_summary.json`
- `artifacts/experiment_comparison.json`

MLflow also stored the two successful experiment runs and their logged model artifacts in its local tracking store.

## 8. Conclusion

Two Random Forest hyperparameter configurations were successfully trained and compared using MLflow.

RF_Config_2, with 300 estimators and a maximum depth of 8, achieved the better validation F1-score and was selected for final independent testing.

The independent test F1-score was 0.40, with a recall of 0.2667. Although the selected configuration performed better than the first configuration on validation data, the model still misses many at-risk students.

Future work should focus on improving recall, investigating class imbalance, reviewing feature quality, and evaluating additional model configurations.

**Week 6 Outcome:** Completed hyperparameter experimentation, MLflow experiment tracking, model comparison, best configuration selection, and independent test evaluation.