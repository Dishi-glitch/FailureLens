from pydantic import BaseModel, Field


class IncidentAnalysis(BaseModel):
    incident_type: str = Field(
        description="The type of software or ML incident."
    )

    observed_symptoms: list[str] = Field(
        description="Facts directly observed from the incident."
    )

    possible_causes: list[str] = Field(
        description="Possible causes that are hypotheses, not confirmed findings."
    )

    missing_information: list[str] = Field(
        description="Information needed to investigate the incident further."
    )

    recommended_next_investigation: list[str] = Field(
        description="Investigation steps that should be performed next."
    )
