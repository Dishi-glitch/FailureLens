from datetime import datetime, timezone
from pathlib import Path
import json

import pandas as pd
from langchain_core.tools import tool

from src.schemas.evidence import Evidence


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"


def _build_evidence(evidence_id: str, source_tool: str, raw_result: dict, interpretation: str):
    evidence = Evidence(
        evidence_id=evidence_id,
        source_tool=source_tool,
        run_id="FAILURELENS_RUN_001",
        timestamp=datetime.now(timezone.utc).isoformat(),
        raw_result=raw_result,
        interpretation=interpretation,
    )
    return evidence.model_dump()


def _read_csv(filename: str):
    path = ARTIFACTS_DIR / filename
    if not path.exists() or path.stat().st_size == 0:
        return None
    return pd.read_csv(path)


def _artifact_unavailable(tool_name: str, filename: str):
    return _build_evidence(
        f"{tool_name.upper()}_NA",
        tool_name,
        {"artifact_available": False, "artifact": filename},
        f"The artifact {filename} is not populated in this repository snapshot. "
        "No model-failure claim should be derived from this missing artifact.",
    )


@tool
def get_prediction_analysis():
    """Read FailureLens prediction and uncertainty analysis."""
    data = _read_csv("prediction_analysis.csv")
    if data is None:
        return _artifact_unavailable("get_prediction_analysis", "prediction_analysis.csv")

    summary = {"rows": len(data), "columns": list(data.columns)}
    if "margin" in data.columns:
        summary["average_margin"] = float(data["margin"].mean())
    if "correct" in data.columns:
        summary["accuracy"] = float(data["correct"].astype(bool).mean())
        summary["error_count"] = int((~data["correct"].astype(bool)).sum())

    return _build_evidence(
        "ML001",
        "get_prediction_analysis",
        summary,
        "Prediction analysis provides observed prediction behavior and uncertainty signals.",
    )


@tool
def get_failed_examples():
    """Read representative validation examples that the classifier misclassified."""
    data = _read_csv("failed_examples.csv")
    if data is None:
        return _artifact_unavailable("get_failed_examples", "failed_examples.csv")

    return _build_evidence(
        "ML002",
        "get_failed_examples",
        {"rows": len(data), "examples": data.head(10).to_dict(orient="records")},
        "These are observed examples where the classifier predicted the wrong intent.",
    )


@tool
def get_confusion_analysis():
    """Read recurring actual-to-predicted intent confusion patterns."""
    data = _read_csv("confusion_analysis.csv")
    if data is None:
        return _artifact_unavailable("get_confusion_analysis", "confusion_analysis.csv")

    return _build_evidence(
        "ML003",
        "get_confusion_analysis",
        {"rows": len(data), "top_confusions": data.head(10).to_dict(orient="records")},
        "Confusion analysis identifies recurring actual-to-predicted intent error patterns.",
    )


@tool
def get_semantic_analysis():
    """Read semantic similarity analysis for difficult predictions."""
    data = _read_csv("semantic_analysis.csv")
    if data is None:
        return _artifact_unavailable("get_semantic_analysis", "semantic_analysis.csv")

    return _build_evidence(
        "ML004",
        "get_semantic_analysis",
        {"rows": len(data), "analysis": data.head(10).to_dict(orient="records")},
        "Semantic analysis provides a similarity signal for difficult intent boundaries.",
    )


@tool
def get_dataset_analysis():
    """Read dataset and label-quality analysis."""
    path = ARTIFACTS_DIR / "dataset_analysis.json"
    if not path.exists() or path.stat().st_size == 0:
        return _artifact_unavailable("get_dataset_analysis", "dataset_analysis.json")

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return _build_evidence(
        "ML005",
        "get_dataset_analysis",
        data,
        "Dataset analysis provides evidence about class distribution, duplicates, and label-boundary issues.",
    )


@tool
def get_experiment_results():
    """Read controlled model experiment results."""
    data = _read_csv("experiment_results.csv")
    if data is None:
        return _artifact_unavailable("get_experiment_results", "experiment_results.csv")

    return _build_evidence(
        "ML006",
        "get_experiment_results",
        {"experiments": data.to_dict(orient="records")},
        "Controlled experiments compare model configurations under a consistent evaluation setup.",
    )


@tool
def get_failure_taxonomy():
    """Read the measured FailureLens failure taxonomy."""
    data = _read_csv("failure_taxonomy.csv")
    if data is None:
        return _artifact_unavailable("get_failure_taxonomy", "failure_taxonomy.csv")

    return _build_evidence(
        "ML007",
        "get_failure_taxonomy",
        {"failure_categories": data.to_dict(orient="records")},
        "Failure taxonomy organizes observed model failures into measurable categories.",
    )


ML_TOOLS = [
    get_prediction_analysis,
    get_failed_examples,
    get_confusion_analysis,
    get_semantic_analysis,
    get_dataset_analysis,
    get_experiment_results,
    get_failure_taxonomy,
]
