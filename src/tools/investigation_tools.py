from langchain_core.tools import tool
from src.schemas.tool_inputs import (
    ModelMetricsInput,
    ClassMetricsInput,
    FeatureInput,
    ModelComparisonInput,
)
from src.tools.ml_analysis_tools import ML_TOOLS


@tool(args_schema=ModelMetricsInput)
def get_model_metrics(metric: str):
    """Get a specific model metric.

    The metric must be accuracy, precision, recall, or f1.
    """
    metrics = {
        "accuracy": {"current": 0.82, "previous": 0.94, "drop": 0.12},
        "precision": {"current": 0.79, "previous": 0.91, "drop": 0.12},
        "recall": {"current": 0.84, "previous": 0.93, "drop": 0.09},
        "f1": {"current": 0.81, "previous": 0.92, "drop": 0.11},
    }
    return metrics.get(metric, {"error": f"Metric '{metric}' is not available."})


@tool(args_schema=ClassMetricsInput)
def get_class_metrics(class_name: str):
    """Get performance metrics for a specific class."""
    class_metrics = {
        "class_0": {"precision": 0.91, "recall": 0.89, "f1": 0.90},
        "class_1": {"precision": 0.72, "recall": 0.61, "f1": 0.66},
        "class_2": {"precision": 0.84, "recall": 0.81, "f1": 0.82},
    }
    return class_metrics.get(
        class_name,
        {"error": f"Class '{class_name}' is not available."},
    )


@tool
def get_confusion_matrix():
    """Get the current and previous confusion matrix."""
    return {
        "current_confusion_matrix": [
            [850, 120, 30],
            [170, 620, 110],
            [40, 130, 760],
        ],
        "previous_confusion_matrix": [
            [910, 60, 30],
            [70, 850, 80],
            [30, 70, 830],
        ],
    }


@tool
def get_recent_predictions():
    """Get statistics about recent model predictions."""
    return {
        "total_predictions": 10000,
        "correct_predictions": 8200,
        "incorrect_predictions": 1800,
        "prediction_error_rate": 0.18,
        "previous_error_rate": 0.06,
    }


@tool
def get_prediction_distribution():
    """Get the distribution of recent model predictions."""
    return {
        "current_distribution": {
            "class_0": 0.62,
            "class_1": 0.25,
            "class_2": 0.13,
        },
        "previous_distribution": {
            "class_0": 0.45,
            "class_1": 0.35,
            "class_2": 0.20,
        },
        "distribution_changed": True,
    }


@tool
def check_data_drift():
    """Check whether significant data drift has occurred."""
    return {
        "drift_detected": True,
        "drift_score": 0.27,
        "previous_drift_score": 0.08,
        "affected_features": ["customer_age", "transaction_amount"],
    }


@tool(args_schema=FeatureInput)
def check_feature_drift(feature_name: str):
    """Check drift for a specific feature."""
    feature_drift = {
        "customer_age": {"drift_detected": True, "drift_score": 0.31},
        "transaction_amount": {"drift_detected": True, "drift_score": 0.36},
        "account_age": {"drift_detected": False, "drift_score": 0.05},
    }
    return feature_drift.get(
        feature_name,
        {"error": f"Feature '{feature_name}' is not available."},
    )


@tool
def check_data_quality():
    """Check the quality of incoming production data."""
    return {
        "quality_status": "degraded",
        "duplicate_rate": 0.02,
        "invalid_value_rate": 0.01,
        "missing_value_rate": 0.04,
        "previous_missing_value_rate": 0.01,
        "schema_valid": True,
    }


@tool(args_schema=FeatureInput)
def get_feature_statistics(feature_name: str):
    """Get current and previous statistics for a feature."""
    statistics = {
        "customer_age": {
            "current_mean": 42.8,
            "previous_mean": 35.2,
            "current_std": 12.4,
            "previous_std": 10.1,
        },
        "transaction_amount": {
            "current_mean": 842.5,
            "previous_mean": 510.3,
            "current_std": 310.2,
            "previous_std": 180.5,
        },
    }
    return statistics.get(
        feature_name,
        {"error": f"Statistics for '{feature_name}' are not available."},
    )


@tool
def get_missing_value_rates():
    """Get missing value rates for production features."""
    return {
        "current": {
            "customer_age": 0.03,
            "transaction_amount": 0.01,
            "account_age": 0.02,
        },
        "previous": {
            "customer_age": 0.01,
            "transaction_amount": 0.01,
            "account_age": 0.01,
        },
        "missing_values_increased": True,
    }


@tool
def get_model_version():
    """Get the currently deployed model version."""
    return {
        "deployed_model_version": "v2.1",
        "previous_model_version": "v2.0",
        "version_changed": True,
    }


@tool(args_schema=ModelComparisonInput)
def get_model_comparison(current_version: str, previous_version: str):
    """Compare two model versions."""
    return {
        "current_version": current_version,
        "previous_version": previous_version,
        "current_accuracy": 0.82,
        "previous_accuracy": 0.94,
        "accuracy_difference": -0.12,
        "current_f1": 0.81,
        "previous_f1": 0.92,
        "performance_regression": True,
    }


@tool
def get_training_history():
    """Get recent model training history."""
    return {
        "latest_training_run": "train_2026_09_18",
        "previous_training_run": "train_2026_08_25",
        "latest_training_accuracy": 0.86,
        "previous_training_accuracy": 0.95,
        "training_performance_declined": True,
    }


@tool
def get_model_metadata():
    """Get metadata about the deployed model."""
    return {
        "model_name": "customer_risk_classifier",
        "framework": "scikit-learn",
        "model_version": "v2.1",
        "training_run": "train_2026_09_18",
        "feature_count": 24,
        "previous_feature_count": 24,
    }


@tool
def get_deployment_info():
    """Get information about the most recent deployment."""
    return {
        "deployed_model_version": "v2.1",
        "previous_model_version": "v2.0",
        "deployment_time": "yesterday",
        "changes": ["Updated preprocessing pipeline", "Updated model artifact"],
    }


@tool
def get_deployment_history():
    """Get recent deployment history."""
    return {
        "deployments": [
            {"version": "v2.1", "date": "yesterday", "status": "successful"},
            {"version": "v2.0", "date": "2026-08-25", "status": "successful"},
            {"version": "v1.9", "date": "2026-07-30", "status": "successful"},
        ]
    }


@tool
def get_deployment_changes():
    """Get changes introduced by the latest deployment."""
    return {
        "deployment_version": "v2.1",
        "changes": [
            "Updated preprocessing pipeline",
            "Updated model artifact",
            "Updated feature normalization",
            "Changed model configuration",
        ],
        "rollback_available": True,
    }


@tool
def get_service_health():
    """Check health of the prediction service."""
    return {
        "service_status": "healthy",
        "uptime": "99.8%",
        "active_instances": 4,
        "failed_instances": 0,
    }


@tool
def get_latency_metrics():
    """Get current and previous prediction latency."""
    return {
        "current_p95_latency_ms": 185,
        "previous_p95_latency_ms": 120,
        "latency_increased": True,
        "current_p99_latency_ms": 310,
        "previous_p99_latency_ms": 190,
    }


@tool
def get_error_rates():
    """Get current and previous prediction service error rates."""
    return {
        "current_error_rate": 0.021,
        "previous_error_rate": 0.004,
        "error_rate_increased": True,
        "timeout_rate": 0.006,
    }


@tool
def get_training_dataset_info():
    """Get information about the dataset used for training."""
    return {
        "dataset_version": "dataset_2026_09_18",
        "previous_dataset_version": "dataset_2026_08_25",
        "training_rows": 850000,
        "previous_training_rows": 910000,
        "feature_count": 24,
        "dataset_changed": True,
    }


@tool
def get_training_run_metadata():
    """Get metadata about the latest training run."""
    return {
        "run_id": "train_2026_09_18",
        "algorithm": "XGBoost",
        "hyperparameters_changed": True,
        "learning_rate": 0.08,
        "previous_learning_rate": 0.05,
        "max_depth": 8,
        "previous_max_depth": 6,
    }


@tool
def get_training_data_quality():
    """Check quality of the training dataset."""
    return {
        "quality_status": "acceptable",
        "missing_value_rate": 0.015,
        "duplicate_rate": 0.008,
        "invalid_value_rate": 0.002,
        "previous_missing_value_rate": 0.009,
    }


@tool
def get_pipeline_changes():
    """Get recent ML pipeline changes."""
    return {
        "changes_detected": True,
        "changes": [
            "Updated preprocessing pipeline",
            "Changed normalization logic",
            "Updated feature transformation",
        ],
    }


@tool
def get_pipeline_status():
    """Check current training and preprocessing pipeline status."""
    return {
        "pipeline_status": "completed",
        "preprocessing_status": "completed",
        "training_status": "completed",
        "validation_status": "completed",
        "pipeline_failed": False,
    }


@tool
def get_recent_incidents():
    """Get recent historical incidents."""
    return {
        "incidents": [
            {
                "incident_id": "INC-102",
                "type": "data_drift",
                "root_cause": "Feature distribution change",
                "resolved": True,
            },
            {
                "incident_id": "INC-108",
                "type": "model_regression",
                "root_cause": "Training configuration change",
                "resolved": True,
            },
            {
                "incident_id": "INC-111",
                "type": "deployment_issue",
                "root_cause": "Preprocessing mismatch",
                "resolved": True,
            },
        ]
    }


@tool
def get_similar_incidents():
    """Find historically similar incidents."""
    return {
        "similar_incidents": [
            {
                "incident_id": "INC-108",
                "similarity_reason": "Model performance degradation after model update",
                "root_cause": "Training configuration change",
            },
            {
                "incident_id": "INC-111",
                "similarity_reason": "Performance degradation after deployment",
                "root_cause": "Preprocessing mismatch",
            },
        ]
    }


@tool
def get_previous_remediations():
    """Get previous remediation actions for similar incidents."""
    return {
        "remediations": [
            {
                "incident_type": "data_drift",
                "action": "Investigate affected features and retrain model",
            },
            {
                "incident_type": "model_regression",
                "action": "Rollback model and compare training configuration",
            },
            {
                "incident_type": "deployment_issue",
                "action": "Rollback preprocessing pipeline",
            },
        ]
    }


TOOLS = [
    get_model_metrics,
    get_class_metrics,
    get_confusion_matrix,
    get_recent_predictions,
    get_prediction_distribution,
    check_data_drift,
    check_feature_drift,
    check_data_quality,
    get_feature_statistics,
    get_missing_value_rates,
    get_model_version,
    get_model_comparison,
    get_training_history,
    get_model_metadata,
    get_deployment_info,
    get_deployment_history,
    get_deployment_changes,
    get_service_health,
    get_latency_metrics,
    get_error_rates,
    get_training_dataset_info,
    get_training_run_metadata,
    get_training_data_quality,
    get_pipeline_changes,
    get_pipeline_status,
    get_recent_incidents,
    get_similar_incidents,
    get_previous_remediations,
    *ML_TOOLS,
]

TOOL_REGISTRY = {
    investigation_tool.name: investigation_tool
    for investigation_tool in TOOLS
}
