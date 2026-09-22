from typing import TypedDict


class InvestigationState(TypedDict):
    incident: str
    investigation_plan: list[str]
    tools_used: list[str]
    tool_results: list[dict]
    tool_errors: list[dict]
    empty_results: list[dict]
    contradictions: list[dict]
    hypotheses: list[dict]
    agent_analysis: str
    recommendations: list[str]
    guardrail_violations: list[str]
    tool_call_count: int
    max_iterations_reached: bool
    continue_investigation: bool
    next_tool: str
    routing_reason: str
    stop_reason: str
    supported_conclusion: bool
    final_conclusion: str
    current_step: str
