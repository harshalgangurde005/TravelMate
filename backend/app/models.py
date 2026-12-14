
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Date,
    Time,
    Text,
    Float,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship

from app.database import Base

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    full_name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# Destination Table
class Destination(Base):

    __tablename__ = "destinations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False,
        index=True
    )

    state = Column(String(100), nullable=False)

    country = Column(
        String(100),
        default="India",
        nullable=False
    )

    description = Column(Text, nullable=False)

    category = Column(String(100), nullable=False)

    best_months = Column(String(150))

    min_budget = Column(Integer)

    max_budget = Column(Integer)

    recommended_days = Column(Integer)

    latitude = Column(Float)

    longitude = Column(Float)

    image_url = Column(String(1000))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # One destination has multiple places
    places = relationship(
        "Place",
        back_populates="destination",
        cascade="all, delete-orphan"
    )


# Tourist Places Table
class Place(Base):

    __tablename__ = "places"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    destination_id = Column(
        Integer,
        ForeignKey("destinations.id"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)

    description = Column(Text, nullable=False)

    category = Column(String(100))

    latitude = Column(Float)

    longitude = Column(Float)

    entry_fee = Column(Float)

    visiting_hours = Column(String(150))

    recommended_hours = Column(Float)

    image_url = Column(String(1000))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Each place belongs to one destination
    destination = relationship(
        "Destination",
        back_populates="places"
    )


# Trip Table
class Trip(Base):

    __tablename__ = "trips"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    destination_id = Column(
        Integer,
        ForeignKey("destinations.id"),
        nullable=False,
        index=True
    )

    title = Column(
        String(150),
        nullable=False
    )

    origin = Column(
        String(150),
        nullable=False
    )

    start_date = Column(
        Date,
        nullable=False
    )

    end_date = Column(
        Date,
        nullable=False
    )

    travelers = Column(
        Integer,
        default=1,
        nullable=False
    )

    budget = Column(
        Integer,
        nullable=False
    )

    interests = Column(Text)

    travel_mode = Column(String(50))

    status = Column(
        String(30),
        default="planned",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Database validation
    __table_args__ = (

        CheckConstraint(
            "end_date >= start_date",
            name="ck_trip_dates"
        ),

        CheckConstraint(
            "travelers > 0",
            name="ck_trip_travelers"
        ),

        CheckConstraint(
            "budget >= 0",
            name="ck_trip_budget"
        ),

        CheckConstraint(
            "status IN ('planned', 'ongoing', 'completed', 'cancelled')",
            name="ck_trip_status"
        ),

    )

    # Relationships
    user = relationship("User")

    destination = relationship("Destination")

    itineraries = relationship(
        "Itinerary",
        back_populates="trip",
        cascade="all, delete-orphan"
    )

# Itinerary Table
class Itinerary(Base):

    __tablename__ = "itineraries"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    trip_id = Column(
        Integer,
        ForeignKey("trips.id"),
        nullable=False,
        index=True
    )

    place_id = Column(
        Integer,
        ForeignKey("places.id"),
        nullable=True
    )

    day_number = Column(
        Integer,
        nullable=False
    )

    activity_order = Column(
        Integer,
        nullable=False
    )

    title = Column(
        String(200),
        nullable=False
    )

    description = Column(Text)

    start_time = Column(Time)

    end_time = Column(Time)

    estimated_cost = Column(
        Integer,
        default=0,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Database validation
    __table_args__ = (

        CheckConstraint(
            "day_number > 0",
            name="ck_itinerary_day"
        ),

        CheckConstraint(
            "activity_order > 0",
            name="ck_itinerary_order"
        ),

        CheckConstraint(
            "estimated_cost >= 0",
            name="ck_itinerary_cost"
        ),

        CheckConstraint(
            "end_time >= start_time",
            name="ck_itinerary_time"
        ),

        UniqueConstraint(
            "trip_id",
            "day_number",
            "activity_order",
            name="uq_itinerary_activity"
        ),

    )

    # Relationships
    trip = relationship(
        "Trip",
        back_populates="itineraries"
    )

    place = relationship("Place")
