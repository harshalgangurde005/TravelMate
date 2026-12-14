
from fastapi import HTTPException

from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError

from app.models import (
    Trip,
    Destination,
    Place,
    Itinerary
)

from app.schemas import (
    TripCreate,
    TripUpdate,
    ItineraryCreate
)


# ==================================================
# 1. CREATE TRIP
# ==================================================

def create_trip(
    db: Session,
    user_id: int,
    trip_data: TripCreate
):

    destination = db.query(Destination).filter(
        Destination.id == trip_data.destination_id
    ).first()

    if destination is None:
        raise HTTPException(
            status_code=404,
            detail="Destination not found"
        )

    new_trip = Trip(
        user_id=user_id,
        **trip_data.model_dump(),
        status="planned"
    )

    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)

    return new_trip


# ==================================================
# 2. GET ALL USER TRIPS
# ==================================================

def get_user_trips(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100
):

    return (
        db.query(Trip)
        .filter(Trip.user_id == user_id)
        .order_by(
            Trip.created_at.desc(),
            Trip.id.desc()
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


# ==================================================
# 3. GET TRIP BY ID
# ==================================================

def get_trip_by_id(
    db: Session,
    trip_id: int,
    user_id: int
):

    trip = (
        db.query(Trip)
        .options(
            selectinload(Trip.destination),
            selectinload(Trip.itineraries)
        )
        .filter(
            Trip.id == trip_id,
            Trip.user_id == user_id
        )
        .first()
    )

    if trip is None:
        raise HTTPException(
            status_code=404,
            detail="Trip not found"
        )

    return trip


# ==================================================
# 4. UPDATE TRIP
# ==================================================

def update_trip(
    db: Session,
    trip_id: int,
    user_id: int,
    trip_data: TripUpdate
):

    trip = get_trip_by_id(
        db,
        trip_id,
        user_id
    )

    update_data = trip_data.model_dump(
        exclude_unset=True
    )

    # Required fields cannot be null
    required_fields = [
        "title",
        "origin",
        "start_date",
        "end_date",
        "travelers",
        "budget",
        "status"
    ]

    for field in required_fields:

        if field in update_data and update_data[field] is None:

            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

    # Validate travel dates
    start_date = update_data.get(
        "start_date",
        trip.start_date
    )

    end_date = update_data.get(
        "end_date",
        trip.end_date
    )

    if end_date < start_date:

        raise HTTPException(
            status_code=422,
            detail="End date cannot be before start date"
        )

    # Calculate trip duration
    total_days = (end_date - start_date).days + 1

    # Validate existing itinerary activities
    for activity in trip.itineraries:

        if activity.day_number > total_days:

            raise HTTPException(
                status_code=409,
                detail="Remove itinerary activities outside the new trip duration first"
            )

    # Allowed trip status transitions
    allowed_transitions = {
        "planned": ["ongoing", "cancelled"],
        "ongoing": ["completed", "cancelled"],
        "completed": [],
        "cancelled": []
    }

    if "status" in update_data:

        new_status = update_data["status"]

        if (
            new_status != trip.status
            and new_status not in allowed_transitions[trip.status]
        ):

            raise HTTPException(
                status_code=409,
                detail="Invalid trip status transition"
            )

    # Update trip fields
    for field, value in update_data.items():

        setattr(trip, field, value)

    db.commit()
    db.refresh(trip)

    return trip


# ==================================================
# 5. DELETE TRIP
# ==================================================

def delete_trip(
    db: Session,
    trip_id: int,
    user_id: int
):

    trip = get_trip_by_id(
        db,
        trip_id,
        user_id
    )

    db.delete(trip)
    db.commit()

    return {
        "message": "Trip deleted successfully"
    }


# ==================================================
# 6. ADD ITINERARY ACTIVITY
# ==================================================

def add_itinerary(
    db: Session,
    trip_id: int,
    user_id: int,
    itinerary_data: ItineraryCreate
):

    # Verify trip ownership
    trip = get_trip_by_id(
        db,
        trip_id,
        user_id
    )

    # Calculate trip duration
    total_days = (
        trip.end_date - trip.start_date
    ).days + 1

    # Validate itinerary day
    if itinerary_data.day_number > total_days:

        raise HTTPException(
            status_code=422,
            detail=f"Trip duration is only {total_days} days"
        )

    # Validate tourist place
    if itinerary_data.place_id is not None:

        place = db.query(Place).filter(
            Place.id == itinerary_data.place_id,
            Place.destination_id == trip.destination_id
        ).first()

        if place is None:

            raise HTTPException(
                status_code=422,
                detail="Tourist place does not belong to this destination"
            )

    # Check duplicate activity order
    existing_activity = db.query(Itinerary).filter(
        Itinerary.trip_id == trip_id,
        Itinerary.day_number == itinerary_data.day_number,
        Itinerary.activity_order == itinerary_data.activity_order
    ).first()

    if existing_activity:

        raise HTTPException(
            status_code=409,
            detail="Activity order already exists for this day"
        )

    # Create new itinerary activity
    new_activity = Itinerary(
        trip_id=trip_id,
        **itinerary_data.model_dump()
    )

    db.add(new_activity)

    try:

        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to save itinerary activity"
        )

    db.refresh(new_activity)

    return new_activity


# ==================================================
# 7. GET COMPLETE ITINERARY
# ==================================================

def get_itinerary(
    db: Session,
    trip_id: int,
    user_id: int
):

    # Verify trip ownership
    get_trip_by_id(
        db,
        trip_id,
        user_id
    )

    return (
        db.query(Itinerary)
        .filter(Itinerary.trip_id == trip_id)
        .order_by(
            Itinerary.day_number,
            Itinerary.activity_order
        )
        .all()
    )


# ==================================================
# 8. DELETE ITINERARY ACTIVITY
# ==================================================

def delete_itinerary(
    db: Session,
    trip_id: int,
    itinerary_id: int,
    user_id: int
):

    # Verify trip ownership
    get_trip_by_id(
        db,
        trip_id,
        user_id
    )

    activity = db.query(Itinerary).filter(
        Itinerary.id == itinerary_id,
        Itinerary.trip_id == trip_id
    ).first()

    if activity is None:

        raise HTTPException(
            status_code=404,
            detail="Itinerary activity not found"
        )

    db.delete(activity)
    db.commit()

    return {
        "message": "Itinerary activity deleted successfully"
    }
