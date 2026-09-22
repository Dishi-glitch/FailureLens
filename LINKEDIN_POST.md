# LinkedIn post

🚨 **What if an ML model suddenly gets worse after deployment?**

I built **FailureLens — an AI-Assisted Model Autopsy & Reliability System** to investigate that exact problem.

Instead of asking an LLM to guess why a model failed, I designed the system around a stricter principle:

> **The model predicts. Tools produce evidence. The agent reasons. The graph controls the investigation.**

The project combines:

🔹 Classical ML evaluation for a customer-intent classifier
🔹 Error and confusion analysis
🔹 Dataset and failure-pattern analysis
🔹 Controlled experiment evidence
🔹 LangChain tool integration
🔹 LangGraph stateful investigation
🔹 Conditional routing and investigation loops
🔹 Gemini as the reasoning layer
🔹 Evidence vs hypothesis separation
🔹 Guardrails, failure handling and stopping criteria

The interesting part was moving from a fixed workflow:

`plan → tool → report`

to an investigation loop:

`tool → evidence → reasoning → more evidence? → next tool → ... → validated report`

One design rule I cared about throughout the project:

**Never let the LLM invent the evidence.**

That forced me to think more carefully about tool design, state management, routing, failure handling and what a model can actually conclude from the available evidence.

This project also helped me understand that building an AI agent is much more than connecting an LLM to tools — the difficult part is controlling the system around the LLM.

Tech stack:
Python • Pandas • scikit-learn • LangChain • LangGraph • Gemini • Pydantic • Pytest

More importantly, I learned how to build a system that can investigate model failures while remaining bounded, traceable and explainable.

#MachineLearning #AI #AgenticAI #LangGraph #LangChain #MLOps #ModelReliability #GenerativeAI #LearningInPublic #Python
