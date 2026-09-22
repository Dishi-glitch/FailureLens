from src.graph.graph import build_graph
from app.main import initial_state


def test_investigation_loops_without_llm():
    app = build_graph(llm=None)
    result = app.invoke(initial_state)

    assert result["tool_call_count"] > 1
    assert len(result["tools_used"]) == result["tool_call_count"]
    assert len(result["tools_used"]) == len(set(result["tools_used"]))
    assert result["current_step"] == "investigation_completed"


def test_no_false_all_evidence_claim():
    app = build_graph(llm=None)
    result = app.invoke(initial_state)

    assert "all evidence" not in result["final_conclusion"].lower()
    assert len(result["tool_results"]) == len(result["tools_used"])
