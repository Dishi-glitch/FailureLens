import json
from typing import Any

from pydantic import ValidationError

from src.agents.state import InvestigationState
from src.schemas.tool_inputs import (
    ModelMetricsInput,
    ClassMetricsInput,
    FeatureInput,
    ModelComparisonInput,
)
from src.tools.investigation_tools import TOOL_REGISTRY


# Hard safety limit for autonomous investigation.
MAX_TOOL_CALLS = 6


# Static priority keeps the demo deterministic and auditable.
TOOL_PRIORITY = [
    "get_model_metrics",
    "get_model_comparison",
    "check_data_drift",
    "get_deployment_changes",
    "get_pipeline_changes",
    "get_confusion_analysis",
    "get_failed_examples",
    "get_prediction_analysis",
    "get_experiment_results",
    "get_failure_taxonomy",
    "get_semantic_analysis",
    "get_dataset_analysis",
    "get_training_history",
    "get_error_rates",
    "get_service_health",
]


def incident_intake(state: InvestigationState):
    print("\n===== INCIDENT INTAKE =====\n")
    print("Incident received:")
    print(state["incident"])

    return {
        "current_step": "incident_intake_completed",
        "stop_reason": "",
    }


def plan_investigation(state: InvestigationState):
    print("\n===== INVESTIGATION PLANNING =====\n")

    # The plan contains both FailureLens model evidence and operational evidence.
    investigation_plan = [
        tool_name
        for tool_name in TOOL_PRIORITY
        if tool_name in TOOL_REGISTRY
    ]

    print("Investigation plan:")
    print(investigation_plan)

    return {
        "investigation_plan": investigation_plan,
        "next_tool": investigation_plan[0] if investigation_plan else "",
        "current_step": "plan_investigation_completed",
    }


def validate_tool(tool_name: str):
    return TOOL_REGISTRY.get(tool_name)


def validate_tool_arguments(tool_name: str, tool_arguments: dict):
    argument_schemas = {
        "get_model_metrics": ModelMetricsInput,
        "get_class_metrics": ClassMetricsInput,
        "check_feature_drift": FeatureInput,
        "get_feature_statistics": FeatureInput,
        "get_model_comparison": ModelComparisonInput,
    }

    schema = argument_schemas.get(tool_name)

    if schema is None:
        if tool_arguments == {}:
            return {"valid": True, "error": None}
        return {
            "valid": False,
            "error": f"Tool '{tool_name}' does not accept arguments.",
        }

    try:
        schema.model_validate(tool_arguments)
        return {"valid": True, "error": None}
    except ValidationError as error:
        return {"valid": False, "error": str(error)}


def is_empty_result(tool_result):
    if tool_result is None:
        return True
    if tool_result == {} or tool_result == []:
        return True
    if isinstance(tool_result, str) and not tool_result.strip():
        return True
    return False


def get_tool_arguments(tool_name: str):
    return {
        "get_model_metrics": {"metric": "accuracy"},
        "get_class_metrics": {"class_name": "class_1"},
        "check_feature_drift": {"feature_name": "customer_age"},
        "get_feature_statistics": {"feature_name": "customer_age"},
        "get_model_comparison": {
            "current_version": "v2.1",
            "previous_version": "v2.0",
        },
    }.get(tool_name, {})


def execute_tool(state: InvestigationState):
    print("\n===== TOOL EXECUTION =====\n")

    tool_name = state.get("next_tool", "")
    executed_tools = state["tools_used"]

    # Never execute a tool twice in the same investigation.
    if tool_name in executed_tools:
        remaining = [
            name
            for name in state["investigation_plan"]
            if name not in executed_tools
        ]
        tool_name = remaining[0] if remaining else ""

    if not tool_name:
        print("No unused investigation tool is available.")
        return {
            "continue_investigation": False,
            "stop_reason": "no_available_tool",
            "current_step": "no_available_tool",
        }

    print("Tool selected:", tool_name)

    if state["tool_call_count"] >= MAX_TOOL_CALLS:
        print("Maximum tool call limit reached.")
        return {
            "max_iterations_reached": True,
            "continue_investigation": False,
            "stop_reason": "maximum_tool_calls_reached",
            "guardrail_violations": state["guardrail_violations"]
            + ["Maximum tool call limit reached."],
            "current_step": "maximum_iterations_reached",
        }

    selected_tool = validate_tool(tool_name)

    if selected_tool is None:
        error = "Requested tool does not exist."
        print("Tool failure:", error)
        return {
            "tool_errors": state["tool_errors"] + [{"tool": tool_name, "error": error}],
            "guardrail_violations": state["guardrail_violations"]
            + [f"Invalid tool requested: {tool_name}"],
            "tool_call_count": state["tool_call_count"] + 1,
            "continue_investigation": False,
            "stop_reason": "tool_failure",
            "current_step": "tool_failure",
        }

    tool_arguments = get_tool_arguments(tool_name)
    print("Tool arguments:", tool_arguments)

    argument_validation = validate_tool_arguments(tool_name, tool_arguments)
    if not argument_validation["valid"]:
        error = argument_validation["error"]
        print("Invalid tool arguments:", error)
        return {
            "tool_errors": state["tool_errors"] + [{
                "tool": tool_name,
                "arguments": tool_arguments,
                "error": error,
            }],
            "guardrail_violations": state["guardrail_violations"]
            + [f"Invalid arguments for tool: {tool_name}"],
            "tool_call_count": state["tool_call_count"] + 1,
            "continue_investigation": False,
            "stop_reason": "invalid_tool_arguments",
            "current_step": "invalid_tool_arguments",
        }

    try:
        tool_result = selected_tool.invoke(tool_arguments)
    except Exception as error:
        print("Tool execution failed:", str(error))
        return {
            "tool_errors": state["tool_errors"] + [{
                "tool": tool_name,
                "arguments": tool_arguments,
                "error": str(error),
            }],
            "guardrail_violations": state["guardrail_violations"]
            + [f"Tool execution failed: {tool_name}"],
            "tool_call_count": state["tool_call_count"] + 1,
            "continue_investigation": False,
            "stop_reason": "tool_failure",
            "current_step": "tool_failure",
        }

    print("Tool result:", tool_result)

    updated_tools = state["tools_used"] + [tool_name]
    call_count = state["tool_call_count"] + 1

    if is_empty_result(tool_result):
        print("Tool returned an empty result.")
        return {
            "tools_used": updated_tools,
            "empty_results": state["empty_results"] + [{
                "tool": tool_name,
                "arguments": tool_arguments,
            }],
            "tool_call_count": call_count,
            "guardrail_violations": state["guardrail_violations"]
            + [f"Empty result returned by tool: {tool_name}"],
            "continue_investigation": False,
            "stop_reason": "empty_evidence",
            "current_step": "empty_tool_result",
        }

    updated_results = state["tool_results"] + [{
        "tool": tool_name,
        "arguments": tool_arguments,
        "result": tool_result,
    }]

    return {
        "tools_used": updated_tools,
        "tool_results": updated_results,
        "tool_call_count": call_count,
        "current_step": "execute_tool_completed",
    }


def detect_contradictions(state: InvestigationState):
    contradictions = []
    results = state["tool_results"]

    for first_index in range(len(results)):
        for second_index in range(first_index + 1, len(results)):
            first_data = results[first_index]["result"]
            second_data = results[second_index]["result"]

            if (
                isinstance(first_data, dict)
                and isinstance(second_data, dict)
                and "drift_detected" in first_data
                and "drift_detected" in second_data
                and first_data["drift_detected"] != second_data["drift_detected"]
            ):
                contradictions.append({
                    "type": "data_drift",
                    "first_evidence": first_data,
                    "second_evidence": second_data,
                })

            if (
                isinstance(first_data, dict)
                and isinstance(second_data, dict)
                and "deployed_model_version" in first_data
                and "deployed_model_version" in second_data
                and first_data["deployed_model_version"] != second_data["deployed_model_version"]
            ):
                contradictions.append({
                    "type": "model_version",
                    "first_evidence": first_data,
                    "second_evidence": second_data,
                })

    return contradictions


def _result_for_tool(state: InvestigationState, tool_name: str):
    for item in state["tool_results"]:
        if item["tool"] == tool_name:
            return item["result"]
    return None


def _evidence_supports_stop(state: InvestigationState) -> tuple[bool, str]:
    """Use deterministic evidence rules before allowing a final report."""
    metrics = _result_for_tool(state, "get_model_metrics")
    comparison = _result_for_tool(state, "get_model_comparison")
    drift = _result_for_tool(state, "check_data_drift")
    deployment = _result_for_tool(state, "get_deployment_changes")
    pipeline = _result_for_tool(state, "get_pipeline_changes")
    confusion = _result_for_tool(state, "get_confusion_analysis")

    if metrics and comparison and drift and deployment and pipeline:
        return True, (
            "The investigation has direct evidence of performance regression, "
            "data drift, a model-version change, and preprocessing/pipeline changes. "
            "The evidence supports targeted root-cause hypotheses, but does not prove "
            "which change caused the regression without a controlled rollback or ablation."
        )

    if metrics and confusion and state["tool_call_count"] >= 4:
        return True, (
            "The investigation has sufficient model-performance and failure-pattern "
            "evidence for a bounded diagnosis. A causal root cause remains unconfirmed."
        )

    return False, "More evidence is needed before producing the final diagnosis."


def analyze_evidence(state: InvestigationState):
    print("\n===== EVIDENCE ANALYSIS =====\n")

    for result in state["tool_results"]:
        print(result)

    contradictions = detect_contradictions(state)
    if contradictions:
        print("\n===== CONTRADICTIONS DETECTED =====\n")
        for contradiction in contradictions:
            print(contradiction)
    else:
        print("\nNo contradictions detected.")

    enough, reason = _evidence_supports_stop(state)
    remaining_tools = [
        name
        for name in state["investigation_plan"]
        if name not in state["tools_used"]
    ]

    continue_investigation = not enough
    next_tool = remaining_tools[0] if remaining_tools else ""
    stop_reason = "evidence_sufficient" if enough else ""

    if state["tool_call_count"] >= MAX_TOOL_CALLS:
        continue_investigation = False
        stop_reason = "maximum_tool_calls_reached"
        reason = "The maximum safe tool-call limit has been reached."
    elif not remaining_tools:
        continue_investigation = False
        stop_reason = "investigation_plan_exhausted"
        reason = "All planned tools have been executed."
    elif state["tool_errors"]:
        continue_investigation = False
        stop_reason = "tool_failure"
        reason = "Investigation stopped because a tool failed."
    elif state["empty_results"]:
        continue_investigation = False
        stop_reason = "empty_evidence"
        reason = "Investigation stopped because a tool returned empty evidence."

    print("\n===== ROUTING DECISION =====")
    print("Continue investigation:", continue_investigation)
    print("Next tool:", next_tool)
    print("Reason:", reason)

    return {
        "contradictions": contradictions,
        "continue_investigation": continue_investigation,
        "next_tool": next_tool,
        "routing_reason": reason,
        "stop_reason": stop_reason,
        "current_step": "analyze_evidence_completed",
    }


def _build_local_agent_analysis(state: InvestigationState) -> dict[str, Any]:
    """Fallback reasoning used when Gemini is unavailable."""
    observed = []
    hypotheses = []
    recommendations = []

    for item in state["tool_results"]:
        result = item["result"]
        tool_name = item["tool"]
        observed.append(f"{tool_name}: {result}")

    metrics = _result_for_tool(state, "get_model_metrics")
    drift = _result_for_tool(state, "check_data_drift")
    deployment = _result_for_tool(state, "get_deployment_changes")
    pipeline = _result_for_tool(state, "get_pipeline_changes")
    confusion = _result_for_tool(state, "get_confusion_analysis")

    if metrics and metrics.get("drop"):
        hypotheses.append({
            "hypothesis": "Model or pipeline regression after deployment",
            "supporting_evidence": ["Observed accuracy regression."],
            "status": "plausible",
        })

    if drift and drift.get("drift_detected"):
        hypotheses.append({
            "hypothesis": "Production data drift contributed to the degradation",
            "supporting_evidence": [
                f"Drift score increased to {drift.get('drift_score')}.",
                f"Affected features: {drift.get('affected_features', [])}.",
            ],
            "status": "plausible",
        })

    if deployment or pipeline:
        hypotheses.append({
            "hypothesis": "A deployment or preprocessing change contributed to the degradation",
            "supporting_evidence": [
                "Recent deployment/pipeline changes were observed."
            ],
            "status": "plausible",
        })

    if confusion:
        recommendations.append(
            "Inspect the recurring intent confusion patterns and representative failed examples."
        )

    if drift:
        recommendations.append(
            "Compare affected feature distributions against the training/reference population."
        )

    if deployment or pipeline:
        recommendations.append(
            "Run a rollback or controlled preprocessing comparison before declaring a causal root cause."
        )

    return {
        "observed_evidence": observed,
        "hypotheses": hypotheses,
        "missing_evidence": [
            "A causal rollback/ablation result if the exact regression source must be confirmed."
        ],
        "recommendations": recommendations,
    }


def agent_reasoning(state: InvestigationState, llm=None):
    """Reason over evidence; never create evidence."""
    local = _build_local_agent_analysis(state)

    if llm is None:
        return {
            "agent_analysis": json.dumps(local, indent=2),
            "hypotheses": local["hypotheses"],
            "recommendations": local["recommendations"],
            "current_step": "agent_reasoning_completed",
        }

    evidence_text = json.dumps(state["tool_results"], indent=2, default=str)

    prompt = f"""
You are the reasoning layer of FailureLens, an evidence-driven ML model-autopsy system.

INCIDENT:
{state['incident']}

OBSERVED EVIDENCE:
{evidence_text}

Rules:
1. Use only the supplied evidence.
2. Never invent metrics, examples, causes, experiments, or tool results.
3. Separate observed evidence from hypotheses.
4. A hypothesis is not a confirmed root cause.
5. State what evidence is still missing.
6. Recommend only investigation or remediation actions supported by the evidence.

Return JSON with exactly these keys:
observed_evidence: list[str]
hypotheses: list[dict]
missing_evidence: list[str]
recommendations: list[str]
"""

    try:
        response = llm.invoke(prompt)
        content = response.content if hasattr(response, "content") else str(response)
        parsed = _parse_json_response(content)
        if not isinstance(parsed, dict):
            raise ValueError("Gemini returned a non-object response.")

        return {
            "agent_analysis": json.dumps(parsed, indent=2),
            "hypotheses": parsed.get("hypotheses", []),
            "recommendations": parsed.get("recommendations", []),
            "current_step": "agent_reasoning_completed",
        }
    except Exception as error:
        print("Gemini reasoning unavailable; using deterministic fallback:", str(error))
        return {
            "agent_analysis": json.dumps({
                **local,
                "llm_fallback": str(error),
            }, indent=2),
            "hypotheses": local["hypotheses"],
            "recommendations": local["recommendations"],
            "guardrail_violations": state["guardrail_violations"]
            + ["Gemini reasoning failed; deterministic evidence reasoning was used."],
            "current_step": "agent_reasoning_fallback",
        }


def _parse_json_response(content: str):
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "", 1).replace("```", "").strip()
    return json.loads(cleaned)


def route_after_analysis(state: InvestigationState):
    if state["continue_investigation"]:
        return "execute_tool"
    return "validate_conclusion"


def validate_conclusion(state: InvestigationState):
    print("\n===== CONCLUSION VALIDATION =====\n")

    if state["max_iterations_reached"] or state["stop_reason"] == "maximum_tool_calls_reached":
        conclusion = (
            "Investigation stopped at the safety limit. The collected evidence can "
            "support hypotheses, but no causal root cause is confirmed."
        )
        return {
            "supported_conclusion": False,
            "final_conclusion": conclusion,
            "guardrail_violations": state["guardrail_violations"]
            + ["Root cause conclusion blocked at maximum iteration limit."],
            "current_step": "conclusion_blocked",
        }

    if state["tool_errors"]:
        conclusion = "A root cause cannot be confirmed because an investigation tool failed."
        return {
            "supported_conclusion": False,
            "final_conclusion": conclusion,
            "current_step": "conclusion_blocked",
        }

    if state["empty_results"]:
        conclusion = "A root cause cannot be confirmed because required evidence was empty."
        return {
            "supported_conclusion": False,
            "final_conclusion": conclusion,
            "current_step": "conclusion_blocked",
        }

    if state["contradictions"]:
        conclusion = "A root cause cannot be confirmed because collected evidence contains contradictions."
        return {
            "supported_conclusion": False,
            "final_conclusion": conclusion,
            "current_step": "conclusion_blocked",
        }

    if not state["tool_results"]:
        conclusion = "A root cause cannot be confirmed because no valid evidence was collected."
        return {
            "supported_conclusion": False,
            "final_conclusion": conclusion,
            "current_step": "conclusion_blocked",
        }

    tools_used = ", ".join(state["tools_used"])
    conclusion = (
        f"The incident is confirmed to involve model performance degradation. "
        f"The investigation collected {len(state['tool_results'])} evidence source(s): "
        f"{tools_used}. The evidence supports one or more plausible causes, but "
        f"a causal root cause should only be confirmed after a controlled rollback, "
        f"ablation, or equivalent causal validation."
    )

    return {
        "supported_conclusion": True,
        "final_conclusion": conclusion,
        "current_step": "conclusion_validated",
    }


def finalize_investigation(state: InvestigationState):
    print("\n===== FINAL INVESTIGATION RESULT =====\n")
    print("Final conclusion:")
    print(state["final_conclusion"])

    print("\nAgent analysis:")
    print(state["agent_analysis"])

    print("\nHypotheses:")
    print(json.dumps(state["hypotheses"], indent=2))

    print("\nRecommendations:")
    for recommendation in state["recommendations"]:
        print("-", recommendation)

    print("\nTools used:")
    print(state["tools_used"])

    print("\nTool errors:")
    print(state["tool_errors"])

    print("\nEmpty results:")
    print(state["empty_results"])

    print("\nContradictions:")
    print(state["contradictions"])

    print("\nGuardrail violations:")
    print(state["guardrail_violations"])

    print("\nTotal tool calls:")
    print(state["tool_call_count"])

    return {"current_step": "investigation_completed"}
