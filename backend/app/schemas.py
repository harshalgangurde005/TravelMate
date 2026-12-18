
# ============================================================
# app/schemas.py
# ============================================================

from datetime import datetime, date, time
from typing import Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    model_validator
)


# ==================================================
# 1. USER AUTHENTICATION SCHEMAS
# ==================================================


# User Registration
class UserCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


# User Login
class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        max_length=128
    )


# User Response
class UserResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# JWT Token Response
class Token(BaseModel):

    access_token: str
    token_type: str = "bearer"


# ==================================================
# 2. DESTINATION SCHEMAS
# ==================================================


# Destination Base Schema
class DestinationBase(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    state: str = Field(max_length=100)

    country: str = "India"

    description: str

    category: str = Field(max_length=100)

    best_months: str | None = None

    min_budget: int | None = Field(
        default=None,
        ge=0
    )

    max_budget: int | None = Field(
        default=None,
        ge=0
    )

    recommended_days: int | None = Field(
        default=None,
        ge=1
    )

    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    image_url: str | None = None


# Create Destination
class DestinationCreate(DestinationBase):
    pass


# Destination Response
class DestinationResponse(DestinationBase):

    id: int

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# ==================================================
# 3. TOURIST PLACE SCHEMAS
# ==================================================


# Tourist Place Base Schema
class PlaceBase(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=150
    )

    description: str

    category: str | None = None

    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    entry_fee: float | None = Field(
        default=None,
        ge=0
    )

    visiting_hours: str | None = None

    recommended_hours: float | None = Field(
        default=None,
        gt=0
    )

    image_url: str | None = None


# Create Tourist Place
class PlaceCreate(PlaceBase):

    destination_id: int = Field(gt=0)


# Tourist Place Response
class PlaceResponse(PlaceBase):

    id: int

    destination_id: int

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# Destination Details with Tourist Places
class DestinationDetailResponse(DestinationResponse):

    places: list[PlaceResponse] = Field(
        default_factory=list
    )


# ==================================================
# 4. TRIP MANAGEMENT SCHEMAS
# ==================================================


# Allowed Trip Statuses
TripStatus = Literal[
    "planned",
    "ongoing",
    "completed",
    "cancelled"
]


# Trip Base Schema
class TripBase(BaseModel):

    destination_id: int = Field(gt=0)

    title: str = Field(
        min_length=2,
        max_length=150
    )

    origin: str = Field(
        min_length=2,
        max_length=150
    )

    start_date: date

    end_date: date

    travelers: int = Field(
        default=1,
        ge=1
    )

    budget: int = Field(ge=0)

    interests: str | None = None

    travel_mode: str | None = Field(
        default=None,
        max_length=50
    )

    # Validate Travel Dates
    @model_validator(mode="after")
    def validate_dates(self):

        if self.end_date < self.start_date:

            raise ValueError(
                "End date cannot be before start date"
            )

        return self


# Create Trip
class TripCreate(TripBase):
    pass


# Trip Response
class TripResponse(TripBase):

    id: int

    user_id: int

    status: TripStatus

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# Update Trip
class TripUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    origin: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    start_date: date | None = None

    end_date: date | None = None

    travelers: int | None = Field(
        default=None,
        ge=1
    )

    budget: int | None = Field(
        default=None,
        ge=0
    )

    interests: str | None = None

    travel_mode: str | None = Field(
        default=None,
        max_length=50
    )

    status: TripStatus | None = None

    # Validate Updated Travel Dates
    @model_validator(mode="after")
    def validate_dates(self):

        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):

            raise ValueError(
                "End date cannot be before start date"
            )

        return self


# ==================================================
# 5. ITINERARY SCHEMAS
# ==================================================


# Itinerary Base Schema
class ItineraryBase(BaseModel):

    place_id: int | None = Field(
        default=None,
        gt=0
    )

    day_number: int = Field(ge=1)

    activity_order: int = Field(ge=1)

    title: str = Field(
        min_length=2,
        max_length=200
    )

    description: str | None = None

    start_time: time | None = None

    end_time: time | None = None

    estimated_cost: int = Field(
        default=0,
        ge=0
    )

    # Validate Activity Timings
    @model_validator(mode="after")
    def validate_times(self):

        # Activities use local time without timezone offsets
        for activity_time in (self.start_time, self.end_time):

            if (
                activity_time is not None
                and activity_time.tzinfo is not None
            ):

                raise ValueError(
                    "Activity time must not contain a timezone"
                )

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time < self.start_time
        ):

            raise ValueError(
                "End time cannot be before start time"
            )

        return self


# Create Itinerary Activity
class ItineraryCreate(ItineraryBase):
    pass


# Itinerary Response
class ItineraryResponse(ItineraryBase):

    id: int

    trip_id: int

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# ==================================================
# 6. COMPLETE TRIP DETAILS SCHEMA
# ==================================================


# Trip Details with Destination and Itinerary
class TripDetailResponse(TripResponse):

    destination: DestinationResponse

    itineraries: list[ItineraryResponse] = Field(
        default_factory=list
    )


# ============================================================
# app/ai_schemas.py
# ============================================================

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


# ============================================================
# app/rag_schemas.py
# ============================================================

from pydantic import BaseModel, Field, ConfigDict


class RAGRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    top_k: int | None = Field(
        default=None,
        ge=1,
        le=20
    )


class RAGSource(BaseModel):

    title: str
    source: str


class RAGResponse(BaseModel):

    success: bool
    question: str
    response: str
    sources: list[RAGSource]
    total_documents: int


class RAGSearchResponse(BaseModel):

    query: str
    context: str
    sources: list[RAGSource]
    total_documents: int


class RAGHealthResponse(BaseModel):

    status: str
    index_name: str
    total_vectors: int
    dimensions: int
    embedding_model: str


# ============================================================
# app/workflow_schemas.py
# ============================================================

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


# ==================================================
# MULTI-AGENT WORKFLOW SCHEMAS
# ==================================================

from typing import Any


# --------------------------------------------------
# Multi-Agent Chat Request
# --------------------------------------------------

class MultiAgentChatRequest(WorkflowChatRequest):
    pass


# --------------------------------------------------
# Agent Execution History
# --------------------------------------------------

class AgentExecutionResponse(BaseModel):

    agent: str

    task: str

    status: Literal[
        "pending",
        "processing",
        "completed",
        "failed",
        "needs_input"
    ]

    started_at: str

    completed_at: str | None = None

    error: str | None = None


# --------------------------------------------------
# Agent Source Information
# --------------------------------------------------

class MultiAgentSourceResponse(BaseModel):

    title: str

    source: str


# --------------------------------------------------
# Individual Agent Result
# --------------------------------------------------

class MultiAgentResultResponse(BaseModel):

    agent: str

    success: bool

    status: Literal[
        "pending",
        "processing",
        "completed",
        "failed",
        "needs_input"
    ]

    response: str

    data: dict[str, Any] = Field(
        default_factory=dict
    )

    tools_used: list[str] = Field(
        default_factory=list
    )

    sources: list[MultiAgentSourceResponse] = Field(
        default_factory=list
    )

    error: str | None = None


# --------------------------------------------------
# Multi-Agent Chat Response
# --------------------------------------------------

class MultiAgentChatResponse(BaseModel):

    success: bool

    session_id: UUID

    question: str

    intent: str

    requirements: TravelRequirementsResponse

    response: str

    completed_agents: list[str] = Field(
        default_factory=list
    )

    failed_agents: list[str] = Field(
        default_factory=list
    )

    agent_results: dict[
        str, MultiAgentResultResponse
    ] = Field(default_factory=dict)

    execution_history: list[
        AgentExecutionResponse
    ] = Field(default_factory=list)

    agent_execution_count: int = Field(
        default=0,
        ge=0
    )

    tools_used: list[str] = Field(
        default_factory=list
    )

    sources: list[MultiAgentSourceResponse] = Field(
        default_factory=list
    )

    memory_loaded: bool = False

    memory_saved: bool = False

    status: Literal[
        "pending",
        "processing",
        "completed",
        "failed",
        "needs_input"
    ]

    error: str | None = None


# --------------------------------------------------
# Multi-Agent Session Response
# --------------------------------------------------

class MultiAgentSessionResponse(WorkflowSessionResponse):

    completed_agents: list[str] = Field(
        default_factory=list
    )

    failed_agents: list[str] = Field(
        default_factory=list
    )

    agent_execution_count: int = Field(
        default=0,
        ge=0
    )


# --------------------------------------------------
# Multi-Agent Information Response
# --------------------------------------------------

class MultiAgentInfoResponse(BaseModel):

    name: str

    framework: str

    supervisor: str

    available_agents: list[str]

    total_agents: int

    nodes: list[str]

    max_agent_executions: int

    recursion_limit: int

    memory_enabled: bool

    memory_backend: str

# ==================================================
# TRAVEL SEARCH SCHEMAS
# ==================================================

from datetime import date, datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator


class TravelSearchBase(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        allow_inf_nan=False
    )


class TravelSearchResponse(TravelSearchBase):

    success: bool = True

    provider: str

    data_source: Literal["demo", "live"]

    currency: Literal["INR"] = "INR"

    total_results: int = Field(ge=0)

    cached: bool = False

    searched_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    disclaimer: str

# ==================================================
# HOTEL SEARCH
# ==================================================


class HotelSearchRequest(TravelSearchBase):

    destination: str = Field(
        min_length=2,
        max_length=100
    )

    check_in: date

    check_out: date

    guests: int = Field(
        default=1,
        ge=1,
        le=20
    )

    rooms: int = Field(
        default=1,
        ge=1,
        le=10
    )

    max_price_per_night: float | None = Field(
        default=None,
        gt=0
    )

    min_rating: float | None = Field(
        default=None,
        ge=0,
        le=5
    )

    amenities: list[str] = Field(
        default_factory=list
    )

    sort_by: Literal[
        "price_low",
        "price_high",
        "rating"
    ] = "price_low"

    limit: int = Field(
        default=10,
        ge=1,
        le=50
    )

    @model_validator(mode="after")
    def validate_hotel_search(self):

        if self.check_in < date.today():
            raise ValueError(
                "Check-in date cannot be in the past"
            )

        if self.check_out <= self.check_in:
            raise ValueError(
                "Check-out must be after check-in"
            )

        return self


class HotelSearchResult(TravelSearchBase):

    hotel_id: str

    name: str

    destination: str

    address: str

    description: str = ""

    rating: float | None = Field(
        default=None,
        ge=0,
        le=5
    )

    price_per_room_per_night: float = Field(ge=0)

    total_price: float = Field(ge=0)

    room_type: str

    rooms: int = Field(ge=1)

    nights: int = Field(ge=1)

    amenities: list[str] = Field(
        default_factory=list
    )

    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    image_url: str | None = None

    availability: Literal[
        "available",
        "unavailable",
        "unknown"
    ] = "unknown"


class HotelSearchResponse(TravelSearchResponse):

    destination: str

    check_in: date

    check_out: date

    results: list[HotelSearchResult] = Field(
        default_factory=list
    )

# ==================================================
# FLIGHT SEARCH
# ==================================================


class FlightSearchRequest(TravelSearchBase):

    origin: str = Field(
        min_length=2,
        max_length=100
    )

    destination: str = Field(
        min_length=2,
        max_length=100
    )

    departure_date: date

    passengers: int = Field(
        default=1,
        ge=1,
        le=9
    )

    travel_class: Literal[
        "economy",
        "premium_economy",
        "business",
        "first"
    ] = "economy"

    max_price_per_person: float | None = Field(
        default=None,
        gt=0
    )

    nonstop_only: bool = False

    sort_by: Literal[
        "price_low",
        "price_high",
        "duration"
    ] = "price_low"

    limit: int = Field(
        default=10,
        ge=1,
        le=50
    )

    @model_validator(mode="after")
    def validate_flight_search(self):

        if self.origin.casefold() == self.destination.casefold():
            raise ValueError(
                "Origin and destination must be different"
            )

        if self.departure_date < date.today():
            raise ValueError(
                "Departure date cannot be in the past"
            )

        return self


class FlightSearchResult(TravelSearchBase):

    flight_id: str

    airline: str

    flight_number: str

    origin: str

    destination: str

    origin_airport: str

    destination_airport: str

    departure_time: datetime

    arrival_time: datetime

    duration_minutes: int = Field(gt=0)

    stops: int = Field(ge=0)

    travel_class: str

    price_per_person: float = Field(ge=0)

    passengers: int = Field(ge=1)

    total_price: float = Field(ge=0)

    baggage: str | None = None

    availability: Literal[
        "available",
        "unavailable",
        "unknown"
    ] = "unknown"


class FlightSearchResponse(TravelSearchResponse):

    origin: str

    destination: str

    departure_date: date

    results: list[FlightSearchResult] = Field(
        default_factory=list
    )


    # ==================================================
# TRAIN SEARCH
# ==================================================


class TrainSearchRequest(TravelSearchBase):

    origin: str = Field(
        min_length=2,
        max_length=100
    )

    destination: str = Field(
        min_length=2,
        max_length=100
    )

    travel_date: date

    passengers: int = Field(
        default=1,
        ge=1,
        le=6
    )

    travel_class: Literal[
        "SL",
        "3A",
        "2A",
        "1A",
        "CC",
        "EC",
        "2S",
        "3E"
    ] = "SL"

    max_price_per_person: float | None = Field(
        default=None,
        gt=0
    )

    sort_by: Literal[
        "price_low",
        "price_high",
        "duration"
    ] = "price_low"

    limit: int = Field(
        default=10,
        ge=1,
        le=50
    )

    @model_validator(mode="after")
    def validate_train_search(self):

        if self.origin.casefold() == self.destination.casefold():
            raise ValueError(
                "Origin and destination must be different"
            )

        if self.travel_date < date.today():
            raise ValueError(
                "Travel date cannot be in the past"
            )

        return self


class TrainSearchResult(TravelSearchBase):

    train_id: str

    train_number: str

    train_name: str

    origin: str

    destination: str

    origin_station: str

    destination_station: str

    departure_time: datetime

    arrival_time: datetime

    duration_minutes: int = Field(gt=0)

    travel_class: str

    price_per_person: float = Field(ge=0)

    passengers: int = Field(ge=1)

    total_price: float = Field(ge=0)

    available_seats: int | None = Field(
        default=None,
        ge=0
    )

    availability: Literal[
        "available",
        "unavailable",
        "waitlist",
        "rac",
        "unknown"
    ] = "unknown"


class TrainSearchResponse(TravelSearchResponse):

    origin: str

    destination: str

    travel_date: date

    results: list[TrainSearchResult] = Field(
        default_factory=list
    )