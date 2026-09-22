from src.schemas.evidence import Evidence


def test_evidence_schema():
    evidence = Evidence(
        evidence_id="E001",
        source_tool="get_model_metrics",
        run_id="RUN001",
        timestamp="2026-09-20T12:00:00",
        raw_result={
            "current_accuracy": 0.82,
            "previous_accuracy": 0.94,
            "accuracy_drop": 0.12
        },
        interpretation="Model accuracy decreased from 94% to 82%."
    )

    assert evidence.evidence_id == "E001"
    assert evidence.source_tool == "get_model_metrics"
    assert evidence.raw_result["current_accuracy"] == 0.82