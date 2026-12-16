from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


# Common configuration
class AIRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


# 1. Chatbot request
class ChatRequest(AIRequest):

    message: str = Field(
        min_length=1,
        max_length=2000
    )


# 2. Destination recommendation request
class RecommendationRequest(AIRequest):

    origin: str = Field(min_length=2, max_length=100)

    month: Literal[
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    days: int = Field(ge=1, le=30)

    budget: int = Field(gt=0)

    travelers: int = Field(ge=1, le=50)

    interests: str = Field(
        default="General sightseeing",
        min_length=1,
        max_length=500
    )


# 3. Destination research request
class ResearchRequest(AIRequest):

    destination: str = Field(
        min_length=2,
        max_length=100
    )

    month: Literal[
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]


# 4. Personalized itinerary request
class AIItineraryRequest(AIRequest):

    origin: str = Field(min_length=2, max_length=100)

    destination: str = Field(
        min_length=2,
        max_length=100
    )

    days: int = Field(ge=1, le=30)

    travelers: int = Field(ge=1, le=50)

    budget: int = Field(gt=0)

    interests: str = Field(
        default="General sightseeing",
        min_length=1,
        max_length=500
    )

    travel_mode: Literal[
        "Train",
        "Flight",
        "Bus",
        "Car",
        "Any"
    ] = "Any"


# 5. Destination comparison request
class ComparisonRequest(AIRequest):

    destination_one: str = Field(
        min_length=2,
        max_length=100
    )

    destination_two: str = Field(
        min_length=2,
        max_length=100
    )

    month: Literal[
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    days: int = Field(ge=1, le=30)

    budget: int = Field(gt=0)

    travelers: int = Field(ge=1, le=50)


# 6. Booking assistance request
class BookingAssistanceRequest(AIRequest):

    booking_type: Literal[
        "Hotel",
        "Flight",
        "Train",
        "Bus"
    ]

    origin: str = Field(min_length=2, max_length=100)

    destination: str = Field(
        min_length=2,
        max_length=100
    )

    travel_date: date

    travelers: int = Field(ge=1, le=50)

    budget: int = Field(gt=0)


# Common AI response
class AIResponse(BaseModel):

    success: bool = True

    feature: str

    response: str