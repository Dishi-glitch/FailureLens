# FailureLens — AI-Assisted Model Autopsy & Reliability System

> An evidence-driven AI investigation system for understanding why an ML model fails — without allowing the LLM to invent the evidence.

## Why this project exists

A classifier can have a strong aggregate accuracy while still failing systematically on specific intent boundaries. FailureLens turns model evaluation into an investigation workflow:

**measure → collect evidence → form hypotheses → investigate → validate → recommend**

The project combines a classical customer-intent classifier analysis with a controlled LangGraph agent.

## Core principle

> **The ML model predicts. Deterministic tools produce evidence. The agent reasons over that evidence. The graph controls what the agent is allowed to do.**

The LLM is never treated as the source of truth.

## Architecture

```text
Customer-Intent ML Analysis
        │
        ├── Prediction analysis
        ├── Confusion analysis
        ├── Failed examples
        ├── Semantic analysis
        ├── Dataset analysis
        ├── Controlled experiments
        └── Failure taxonomy
                    │
                    ▼
            Evidence Tool Layer
                    │
                    ▼
             LangGraph State
                    │
                    ▼
              Execute Tool
                    │
                    ▼
             Analyze Evidence
                    │
                    ▼
             Gemini Reasoning
                    │
                    ▼
          Conditional Routing
              │           │
          more data     enough
              │           │
              ▼           ▼
         Execute next   Validate
              │           │
              └─────┐     ▼
                    └── Final Report
```

## What makes it agentic?

The system does not simply run a fixed list of tools.

After each evidence collection step it evaluates whether more evidence is needed. The graph can loop back to another tool or stop safely.

```text
execute_tool
      ↓
analyze_evidence
      ↓
more evidence?
   ↙       ↘
 YES       NO
  ↓         ↓
next tool  validate
  ↓         ↓
  └──────→ report
```

## Safety and reliability controls

- Maximum 6 tool calls per investigation.
- No duplicate tool execution within one run.
- Tool names are validated against a registered tool registry.
- Tool arguments are validated with Pydantic schemas.
- Tool failures are recorded instead of hidden.
- Empty evidence is recorded and stops causal conclusions.
- Contradictory evidence is surfaced.
- Evidence and hypotheses are stored separately.
- The final report lists only tools that actually executed.
- Gemini failures fall back to deterministic evidence reasoning.
- The system never claims a causal root cause without direct causal validation.

## Current incident example

```text
Our customer-intent ML model's accuracy dropped from 94% to 82%
after yesterday's deployment.
```

The investigation can collect evidence about:

1. Model-performance regression
2. Model-version comparison
3. Data drift
4. Deployment changes
5. Pipeline changes
6. Failure patterns in the intent classifier

The example is deliberately designed so that the system can identify plausible causes without pretending that correlation alone proves causality.

## FailureLens ML layer

The repository includes compact evidence fixtures derived from the documented project analysis. They are intentionally summary-level rather than a raw customer-support dataset.

Documented project findings include:

- 26,872 examples
- 27 intent classes
- Approximately 99.11% baseline accuracy
- 2,237 raw duplicate instructions
- Recurring confusion families such as `get_invoice → check_invoice`
- Recurring confusion families such as `cancel_order → change_order`
- Recurring confusion families such as `create_account → delete_account`

The full dataset is not committed to the repository.

## Tech stack

- Python
- scikit-learn / classical ML analysis
- Pandas
- LangChain
- LangGraph
- Gemini
- Pydantic
- Pytest

## Project structure

```text
ai-incident-response-agent/
├── app/
│   └── main.py
├── artifacts/
│   ├── README.md
│   ├── confusion_analysis.csv
│   ├── dataset_analysis.json
│   ├── experiment_results.csv
│   ├── failed_examples.csv
│   ├── failure_taxonomy.csv
│   ├── prediction_analysis.csv
│   └── semantic_analysis.csv
├── data/
│   ├── evaluation/
│   ├── incidents/
│   ├── knowledge_base/
│   └── mock_metrics/
├── notebooks/
├── src/
│   ├── agents/
│   │   └── state.py
│   ├── evaluation/
│   │   └── benchmark.py
│   ├── graph/
│   │   ├── graph.py
│   │   └── nodes.py
│   ├── retrieval/
│   ├── schemas/
│   │   ├── evidence.py
│   │   ├── incident.py
│   │   └── tool_inputs.py
│   └── tools/
│       ├── investigation_tools.py
│       └── ml_analysis_tools.py
├── tests/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup

### 1. Create a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure Gemini

Copy `.env.example` to `.env` and add your key:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.6-flash
```

Gemini is optional. If the key is missing or the model request fails, FailureLens uses its deterministic fallback reasoning layer.

### 4. Run

From the repository root:

```powershell
python -m app.main
```

### 5. Run tests

```powershell
pytest
```

### 6. Run the benchmark

```powershell
python -m src.evaluation.benchmark
```

## What the final system demonstrates

### ML engineering

- Classification evaluation
- Error analysis
- Confusion analysis
- Failure taxonomy
- Dataset diagnostics
- Controlled experiments

### Agent engineering

- Structured state
- Tool registry
- Tool validation
- Evidence collection
- Hypothesis tracking
- Conditional routing
- Investigation loops
- Stopping criteria
- Guardrails
- LLM fallback behavior

### Reliability engineering

- Evidence traceability
- Failure handling
- Contradiction detection
- Bounded autonomy
- Causal-claim discipline
- Reproducible benchmark

## What this project intentionally does NOT build

To keep the system focused, this version does not include:

- Multi-agent orchestration
- MCP
- Autonomous retraining
- Large production databases
- Cloud deployment
- Complex RAG infrastructure
- A large frontend
- Unbounded autonomous tool use

Those can be future extensions rather than requirements for the core project.

## Current limitation

The repository's FailureLens artifacts are compact summary fixtures. For a full internal deployment, export the complete notebook-generated artifacts and replace these files without changing the agent architecture.

## Future extensions

- SHAP-based feature diagnostics
- MLflow experiment tracking
- RAG over model documentation and previous incidents
- Human approval before remediation
- Docker/FastAPI service
- Production observability integration
- Causal rollback/ablation experiments

## Resume description

**FailureLens — AI-Assisted Model Autopsy & Reliability System**

Built an evidence-driven AI system around a classical customer-intent classifier to investigate prediction failures, analyze recurring failure patterns, and generate grounded improvement recommendations using deterministic ML-analysis tools, LangGraph routing, Gemini reasoning, evidence/hypothesis separation, and safety guardrails.
