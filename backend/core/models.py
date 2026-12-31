from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

State = Literal["awaiting_approval", "rejected", "running", "completed", "failed"]
StepType = Literal["retrieve", "summarize"]


class Step(BaseModel):
    type: StepType
    description: str = Field(min_length=1, max_length=300)


class Plan(BaseModel):
    steps: list[Step] = Field(min_length=2, max_length=2)

    def validate_order(self) -> None:
        if [step.type for step in self.steps] != ["retrieve", "summarize"]:
            raise ValueError("Plan must retrieve notes before summarizing.")


class Brief(BaseModel):
    summary: str = Field(min_length=1, max_length=10000)
    key_points: list[str] = Field(min_length=1, max_length=20)
    source_ids: list[str] = Field(min_length=1, max_length=20)
    provider: Literal["demo", "groq"] | None = None
    model: str | None = None


class Instruction(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    instruction: str = Field(min_length=1, max_length=4000)


class DocumentInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=20000)


class Document(DocumentInput):
    id: str


class Workflow(BaseModel):
    id: str
    instruction: str
    plan: Plan
    state: State
    created_at: str
    updated_at: str
    result: Brief | None = None
    error: str | None = None


class WorkflowError(Exception):
    """An actionable workflow failure safe to show in the interface."""
