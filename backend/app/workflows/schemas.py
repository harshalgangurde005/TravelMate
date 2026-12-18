
# ============================================================
# app/workflows/schemas.py
# ============================================================

from typing import Literal

from pydantic import BaseModel, Field

class IntentResult(BaseModel):

    intent: Literal[
        "general",
        "destination",
        "research",
        "itinerary",
        "comparison",
        "booking",
        "budget",
        "unknown"
    ]

class RequirementResult(BaseModel):

    origin: str | None = None

    destination: str | None = None

    start_date: str | None = None

    end_date: str | None = None

    month: str | None = None

    days: int | None = Field(
        default=None,
        ge=1,
        le=365
    )

    travelers: int | None = Field(
        default=None,
        ge=1,
        le=100
    )

    budget: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    interests: list[str] | None = None

    travel_mode: str | None = None


# ============================================================
# app/workflows/multi_agent_schemas.py
# ============================================================

from datetime import date
from typing import Literal
from pydantic import Field

from pydantic import (
    BaseModel,
    Field,
    ConfigDict
)

# Available specialized agents

AgentName = Literal[
    "destination",
    "research",
    "itinerary",
    "comparison",
    "booking",
    "budget"
]

# Agent execution status

AgentStatus = Literal[
    "pending",
    "processing",
    "completed",
    "failed",
    "needs_input"
]

# Common schema configuration

class AgentBaseSchema(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

# Supervisor decision

class SupervisorDecision(AgentBaseSchema):

    next_agent: Literal[
        "destination",
        "research",
        "itinerary",
        "comparison",
        "booking",
        "budget",
        "finish",
        "clarify"
    ]

    reason: str = Field(
        min_length=1,
        max_length=1000
    )

    task: str = Field(
        default="",
        max_length=2000
    )

# Individual task

class AgentTask(AgentBaseSchema):

    agent: AgentName

    task: str = Field(
        min_length=1,
        max_length=2000
    )

    priority: int = Field(
        default=1,
        ge=1,
        le=10
    )

# Complete execution plan

class ExecutionPlan(AgentBaseSchema):

    goal: str = Field(
        min_length=1,
        max_length=2000
    )

    tasks: list[AgentTask] = Field(
        default_factory=list,
        max_length=10
    )

# RAG knowledge source

class AgentSource(AgentBaseSchema):

    title: str

    source: str

# Individual agent result

class AgentResult(AgentBaseSchema):

    agent: AgentName

    success: bool

    status: AgentStatus

    response: str

    data: dict = Field(
        default_factory=dict
    )

    tools_used: list[str] = Field(
        default_factory=list
    )

    sources: list[AgentSource] = Field(
        default_factory=list
    )

    error: str | None = None

# Agent execution history

class AgentExecutionRecord(AgentBaseSchema):

    agent: AgentName

    task: str

    status: AgentStatus

    started_at: str

    completed_at: str | None = None

    error: str | None = None


# ==========================================
# ITINERARY SCHEMAS
# ==========================================

class ItineraryActivity(AgentBaseSchema):

    period: Literal[
        "morning",
        "afternoon",
        "evening",
        "night"
    ]

    title: str = Field(
        min_length=1
    )

    description: str

    location: str

    place_id: int | None = Field(
        default=None,
        ge=1
    )

    estimated_cost: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )


class ItineraryDay(AgentBaseSchema):

    day_number: int = Field(
        ge=1
    )

    title: str

    activities: list[ItineraryActivity] = Field(
        min_length=1
    )

    accommodation: str | None = None

    transportation: str | None = None

    estimated_daily_cost: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )


class StructuredItinerary(AgentBaseSchema):

    title: str

    origin: str | None = None

    destination: str

    total_days: int = Field(
        ge=1,
        le=365
    )

    travelers: int | None = Field(
        default=None,
        ge=1
    )

    currency: Literal["INR"] = "INR"

    budget: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    total_estimated_cost: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    days: list[ItineraryDay] = Field(
        min_length=1
    )

    travel_tips: list[str] = Field(
        default_factory=list
    )

    assumptions: list[str] = Field(
        default_factory=list
    )


class BookingRequirements(AgentBaseSchema):

    booking_type: Literal[
        "hotel",
        "flight",
        "train",
        "bus"
    ] | None = None

    origin: str | None = None

    destination: str | None = None

    travel_date: date | None = None

    check_in: date | None = None

    check_out: date | None = None

    travelers: int | None = Field(
        default=None,
        ge=1,
        le=100
    )

    rooms: int | None = Field(
        default=None,
        ge=1,
        le=100
    )

    budget: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    travel_class: str | None = None

    preferences: list[str] = Field(
        default_factory=list
    )

class BookingAssistance(AgentBaseSchema):

    booking_type: Literal[
        "hotel",
        "flight",
        "train",
        "bus"
    ] | None = None

    requirements: BookingRequirements

    missing_fields: list[str] = Field(
        default_factory=list
    )

    validation_errors: list[str] = Field(
        default_factory=list
    )

    status: Literal[
        "needs_input",
        "ready_for_search"
    ]

    booking_mode: Literal[
        "assistance_only"
    ] = "assistance_only"

    currency: Literal["INR"] = "INR"

    booking_confirmed: Literal[False] = False

    payment_completed: Literal[False] = False

    next_steps: list[str] = Field(
        default_factory=list
    )

    disclaimer: str = (
        "No actual reservation or payment "
        "has been completed."
    )




class BudgetRequirements(AgentBaseSchema):

    destination: str | None = None

    days: int | None = Field(
        default=None,
        ge=1,
        le=365
    )

    travelers: int | None = Field(
        default=None,
        ge=1,
        le=100
    )

    rooms: int | None = Field(
        default=None,
        ge=1,
        le=100
    )

    budget: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    hotel_per_night: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    food_per_person_per_day: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    transport_per_person: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    activities_per_person: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    miscellaneous: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )


class BudgetBreakdown(AgentBaseSchema):

    currency: Literal["INR"] = "INR"

    days: int = Field(ge=1)

    nights: int = Field(ge=0)

    travelers: int = Field(ge=1)

    rooms: int = Field(ge=1)

    accommodation_cost: float = Field(ge=0)

    food_cost: float = Field(ge=0)

    transportation_cost: float = Field(ge=0)

    activities_cost: float = Field(ge=0)

    miscellaneous_cost: float = Field(ge=0)

    total_cost: float = Field(ge=0)

    cost_per_person: float = Field(ge=0)

    budget: float | None = None

    remaining_budget: float | None = None

    budget_shortfall: float | None = None

    within_budget: bool | None = None

    assumptions: list[str] = Field(
        default_factory=list
    )

    recommendations: list[str] = Field(
        default_factory=list
    )




# ==========================================
# Comparison Agent Schemas
# ==========================================


class ComparisonOption(AgentBaseSchema):

    name: str = Field(min_length=1)

    description: str

    estimated_cost: float | None = Field(
        default=None,
        ge=0,
        allow_inf_nan=False
    )

    recommended_days: int | None = Field(
        default=None,
        ge=1
    )

    best_time_to_visit: str | None = None

    advantages: list[str] = Field(
        default_factory=list
    )

    disadvantages: list[str] = Field(
        default_factory=list
    )

    suitable_for: list[str] = Field(
        default_factory=list
    )

    within_budget: bool | None = None


class ComparisonCriterion(AgentBaseSchema):

    criterion: str

    option_values: dict[str, str]

    preferred_option: str | None = None

    explanation: str


class StructuredComparison(AgentBaseSchema):

    title: str

    comparison_type: str

    currency: str = "INR"

    options: list[ComparisonOption] = Field(
        min_length=2
    )

    criteria: list[ComparisonCriterion] = Field(
        default_factory=list
    )

    recommended_option: str | None = None

    recommendation_reason: str

    assumptions: list[str] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )
