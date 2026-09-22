from pydantic import BaseModel, Field


class ModelMetricsInput(BaseModel):
    metric: str = Field(
        description="The model metric to investigate."
    )


class ClassMetricsInput(BaseModel):
    class_name: str = Field(
        description="The class whose performance should be investigated."
    )


class FeatureInput(BaseModel):
    feature_name: str = Field(
        description="The feature to investigate."
    )


class ModelComparisonInput(BaseModel):
    current_version: str = Field(
        description="Current model version."
    )

    previous_version: str = Field(
        description="Previous model version."
    )
