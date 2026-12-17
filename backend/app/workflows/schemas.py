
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