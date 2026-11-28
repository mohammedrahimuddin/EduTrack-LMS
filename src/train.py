
import json
import joblib
import pandas as pd
import mlflow
import mlflow.sklearn

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

from src.config import (
    PROCESSED_DIR,
    ARTIFACT_DIR,
    RISK_MODEL_PATH,
    RISK_METRICS_PATH,
    RISK_SUMMARY_PATH,
    RANDOM_STATE,
)


FEATURES = [
    "lessons_completed",
    "avg_time_per_lesson_mins",
    "quiz_attempts",
    "streak_days",
]

TARGET = "label_at_risk"

EXPERIMENT_NAME = "EduTrack_LMS_RandomForest_Experiments"

CONFIGURATIONS = [
    {
        "name": "RF_Config_1",
        "n_estimators": 100,
        "max_depth": 5,
        "min_samples_leaf": 3,
        "class_weight": "balanced",
    },
    {
        "name": "RF_Config_2",
        "n_estimators": 300,
        "max_depth": 8,
        "min_samples_leaf": 3,
        "class_weight": "balanced",
    },
]


def calculate_metrics(y_true, predictions):
    return {
        "accuracy": round(float(accuracy_score(y_true, predictions)), 4),
        "precision": round(
            float(precision_score(y_true, predictions, zero_division=0)), 4
        ),
        "recall": round(
            float(recall_score(y_true, predictions, zero_division=0)), 4
        ),
        "f1_score": round(
            float(f1_score(y_true, predictions, zero_division=0)), 4
        ),
        "confusion_matrix": confusion_matrix(
            y_true, predictions, labels=[0, 1]
        ).tolist(),
    }


def main():
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    train_path = PROCESSED_DIR / "risk_dataset.csv"
    test_path = PROCESSED_DIR / "risk_test_dataset.csv"

    if not train_path.exists() or not test_path.exists():
        raise FileNotFoundError(
            "Processed datasets not found. "
            "Run python -m src.data_loader first."
        )

    train_data = pd.read_csv(train_path)
    test_data = pd.read_csv(test_path)

    X = train_data[FEATURES]
    y = train_data[TARGET]

    X_test = test_data[FEATURES]
    y_test = test_data[TARGET]

    X_train, X_val, y_train, y_val = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    mlflow.set_experiment(EXPERIMENT_NAME)

    experiment_results = []
    trained_models = {}

    print("Starting Random Forest experiments...")

    for config in CONFIGURATIONS:
        params = {
            key: value
            for key, value in config.items()
            if key != "name"
        }

        with mlflow.start_run(run_name=config["name"]):
            model = RandomForestClassifier(
                **params,
                random_state=RANDOM_STATE,
            )

            model.fit(X_train, y_train)

            predictions = model.predict(X_val)
            metrics = calculate_metrics(y_val, predictions)

            mlflow.log_params(params)
            mlflow.log_param("validation_split", 0.20)
            mlflow.log_param("random_state", RANDOM_STATE)
            mlflow.log_metrics({
                "validation_accuracy": metrics["accuracy"],
                "validation_precision": metrics["precision"],
                "validation_recall": metrics["recall"],
                "validation_f1": metrics["f1_score"],
            })

            mlflow.sklearn.log_model(
                model,
                name="random_forest_model",
                skops_trusted_types=["sklearn.tree._tree.Tree"],
            )

            result = {
                "configuration": config["name"],
                "parameters": params,
                "validation_metrics": metrics,
                "run_id": mlflow.active_run().info.run_id,
            }

            experiment_results.append(result)
            trained_models[config["name"]] = model

            print(f"\n{config['name']}")
            print(json.dumps(metrics, indent=2))

    best_result = max(
        experiment_results,
        key=lambda item: item["validation_metrics"]["f1_score"],
    )

    best_name = best_result["configuration"]
    best_model = trained_models[best_name]

    print(f"\nBest configuration: {best_name}")

    # Evaluate the selected model only once on independent test data.
    test_predictions = best_model.predict(X_test)
    final_metrics = calculate_metrics(y_test, test_predictions)

    joblib.dump(best_model, RISK_MODEL_PATH)

    RISK_METRICS_PATH.write_text(
        json.dumps(final_metrics, indent=2),
        encoding="utf-8",
    )

    summary = {
        "model": "RandomForestClassifier",
        "selection_metric": "validation_f1_score",
        "best_configuration": best_name,
        "training_records": int(len(X_train)),
        "validation_records": int(len(X_val)),
        "independent_test_records": int(len(X_test)),
        "features": FEATURES,
        "target": TARGET,
        "best_parameters": best_result["parameters"],
        "validation_metrics": best_result["validation_metrics"],
        "final_test_metrics": final_metrics,
        "classification_report": classification_report(
            y_test,
            test_predictions,
            labels=[0, 1],
            target_names=["Not At Risk", "At Risk"],
            output_dict=True,
            zero_division=0,
        ),
    }

    RISK_SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    comparison_path = ARTIFACT_DIR / "experiment_comparison.json"
    comparison_path.write_text(
        json.dumps(experiment_results, indent=2),
        encoding="utf-8",
    )

    print("\nEXPERIMENT COMPARISON")
    print(json.dumps(experiment_results, indent=2))

    print("\nBEST CONFIGURATION:", best_name)
    print("\nFINAL INDEPENDENT TEST METRICS")
    print(json.dumps(final_metrics, indent=2))

    print("\nMODEL SAVED:", RISK_MODEL_PATH)
    print("METRICS SAVED:", RISK_METRICS_PATH)
    print("SUMMARY SAVED:", RISK_SUMMARY_PATH)
    print("COMPARISON SAVED:", comparison_path)


if __name__ == "__main__":
    main()
