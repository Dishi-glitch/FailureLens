from src.tools.investigation_tools import (
    get_model_metrics,
    check_data_drift,
    get_model_comparison,
)


def test_model_metrics():
    result = get_model_metrics.invoke({"metric": "accuracy"})
    assert result["current"] == 0.82
    assert result["previous"] == 0.94


def test_data_drift():
    result = check_data_drift.invoke({})
    assert result["drift_detected"] is True


def test_model_comparison():
    result = get_model_comparison.invoke({
        "current_version": "v2.1",
        "previous_version": "v2.0",
    })
    assert result["performance_regression"] is True
