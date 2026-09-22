from pydantic import BaseModel, Field
from typing import Any


# Defining the structure of investigation evidence
class Evidence(BaseModel):
    evidence_id: str = Field(description="Unique identifier for this evidence")
    source_tool: str = Field(description="Tool that produced this evidence")
    run_id: str = Field(description="Unique identifier for the investigation run")
    timestamp: str = Field(description="Time when the evidence was collected")
    raw_result: Any = Field(description="Raw result returned by the tool")
    interpretation: str = Field(description="What the evidence indicates")