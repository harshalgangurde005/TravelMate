
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    ConfigDict
)


# Base request configuration

class WorkflowBaseRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


# Chat request

class WorkflowChatRequest(WorkflowBaseRequest):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    session_id: UUID | None = None


# Travel requirements

class TravelRequirementsResponse(BaseModel):

    origin: str | None = None
    destination: str | None = None

    start_date: str | None = None
    end_date: str | None = None

    month: str | None = None

    days: int | None = None
    travelers: int | None = None
    budget: float | None = None

    interests: list[str] = Field(
        default_factory=list
    )

    travel_mode: str | None = None


# Workflow chat response

class WorkflowChatResponse(BaseModel):

    success: bool

    session_id: UUID

    question: str
    intent: str

    requirements: TravelRequirementsResponse

    response: str

    tools_used: list[str]

    iterations: int | None = None

    memory_loaded: bool
    memory_saved: bool

    status: str

    error: str | None = None


# Conversation message

class WorkflowMessage(BaseModel):

    role: str
    content: str


# Session response

class WorkflowSessionResponse(BaseModel):

    session_id: UUID

    requirements: TravelRequirementsResponse

    intent: str

    history: list[WorkflowMessage]

    status: str

    updated_at: str


# Delete session response

class WorkflowDeleteResponse(BaseModel):

    success: bool
    message: str


# Workflow configuration response

class WorkflowInfoResponse(BaseModel):

    name: str
    framework: str

    nodes: list[str]

    max_agent_iterations: int
    recursion_limit: int

    memory_enabled: bool
    memory_backend: str


# Health check response

class WorkflowHealthResponse(BaseModel):

    status: str
    graph: str
    redis: str
