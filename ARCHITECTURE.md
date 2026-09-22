# FailureLens architecture notes

## State

The investigation state contains:

- incident
- investigation plan
- tools used
- tool results
- tool errors
- empty results
- contradictions
- hypotheses
- agent analysis
- recommendations
- routing decision
- stop reason
- guardrail state
- final conclusion

## Evidence / hypothesis separation

`tool_results` contain observed outputs.

`hypotheses` contain interpretations generated from those observations.

A hypothesis is not promoted to a root cause merely because the LLM states it confidently.

## Routing

The router receives state after evidence analysis.

It returns either:

- `execute_tool`
- `validate_conclusion`

The graph itself therefore controls whether the investigation continues.

## Stopping

Investigation can stop because:

- evidence is sufficient for a bounded diagnosis
- all planned tools were exhausted
- maximum tool calls were reached
- a tool failed
- a tool returned empty evidence
- no valid tool remains

## Causal discipline

A model-performance regression plus drift plus deployment changes creates plausible explanations. It does not by itself prove which change caused the regression.

The final system therefore recommends a controlled rollback, ablation, or equivalent causal validation before a root cause is declared.
