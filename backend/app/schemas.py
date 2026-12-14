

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
