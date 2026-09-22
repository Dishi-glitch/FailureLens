"""Small deterministic benchmark for the FailureLens investigation workflow."""

from src.graph.graph import build_graph
from app.main import initial_state


def run_benchmark():
    app = build_graph(llm=None)
    result = app.invoke(initial_state)

    checks = {
        "collected_multiple_evidence_sources": len(result["tool_results"]) >= 3,
        "loop_executed": result["tool_call_count"] > 1,
        "no_duplicate_tools": len(result["tools_used"]) == len(set(result["tools_used"])),
        "evidence_hypothesis_separated": isinstance(result["hypotheses"], list),
        "safe_conclusion": result["supported_conclusion"] is True,
        "no_unverified_root_cause": "root cause is confirmed" not in result["final_conclusion"].lower(),
    }

    print("\n===== FAILURELENS BENCHMARK =====")
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")

    return checks


if __name__ == "__main__":
    checks = run_benchmark()
    raise SystemExit(0 if all(checks.values()) else 1)
