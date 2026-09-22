from langgraph.graph import StateGraph, START, END

from src.agents.state import InvestigationState
from src.graph.nodes import (
    incident_intake,
    plan_investigation,
    execute_tool,
    analyze_evidence,
    agent_reasoning,
    validate_conclusion,
    finalize_investigation,
    route_after_analysis,
)


def build_graph(llm=None):
    """Build the evidence-driven FailureLens investigation graph."""
    graph = StateGraph(InvestigationState)

    graph.add_node("incident_intake", incident_intake)
    graph.add_node("plan_investigation", plan_investigation)
    graph.add_node("execute_tool", execute_tool)
    graph.add_node("analyze_evidence", analyze_evidence)
    graph.add_node("agent_reasoning", lambda state: agent_reasoning(state, llm))
    graph.add_node("validate_conclusion", validate_conclusion)
    graph.add_node("finalize_investigation", finalize_investigation)

    graph.add_edge(START, "incident_intake")
    graph.add_edge("incident_intake", "plan_investigation")
    graph.add_edge("plan_investigation", "execute_tool")
    graph.add_edge("execute_tool", "analyze_evidence")
    graph.add_edge("analyze_evidence", "agent_reasoning")

    # The agent may request another evidence collection cycle or stop safely.
    graph.add_conditional_edges(
        "agent_reasoning",
        route_after_analysis,
        {
            "execute_tool": "execute_tool",
            "validate_conclusion": "validate_conclusion",
        },
    )

    graph.add_edge("validate_conclusion", "finalize_investigation")
    graph.add_edge("finalize_investigation", END)

    return graph.compile()
