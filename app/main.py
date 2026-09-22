import os
from pathlib import Path

from dotenv import load_dotenv

from src.agents.state import InvestigationState
from src.graph.graph import build_graph


# Load environment variables from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def create_llm():
    """Create Gemini when configured; otherwise use deterministic fallback reasoning."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("GEMINI_API_KEY not found. Running in deterministic fallback mode.")
        return None

    from langchain_google_genai import ChatGoogleGenerativeAI

    model_name = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0,
    )


incident = """
Our customer-intent ML model's accuracy dropped from 94% to 82%
after yesterday's deployment.
""".strip()


initial_state: InvestigationState = {
    "incident": incident,
    "investigation_plan": [],
    "tools_used": [],
    "tool_results": [],
    "tool_errors": [],
    "empty_results": [],
    "contradictions": [],
    "hypotheses": [],
    "agent_analysis": "",
    "recommendations": [],
    "guardrail_violations": [],
    "tool_call_count": 0,
    "max_iterations_reached": False,
    "continue_investigation": True,
    "next_tool": "",
    "routing_reason": "",
    "stop_reason": "",
    "supported_conclusion": False,
    "final_conclusion": "",
    "current_step": "starting",
}


def main():
    llm = create_llm()
    app = build_graph(llm=llm)

    final_state = app.invoke(initial_state)

    print("\n===== FINAL INVESTIGATION STATE =====\n")
    print(final_state)


if __name__ == "__main__":
    main()
