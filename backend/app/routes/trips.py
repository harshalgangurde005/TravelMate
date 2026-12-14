
from fastapi import (
    APIRouter,
    Depends,
    Query,
    status
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User

from app.schemas import (
    TripCreate,
    TripUpdate,
    TripResponse,
    TripDetailResponse
)

from app.services import trip_service


# Create router
router = APIRouter(
    prefix="/trips",
    tags=["Trips"]
)


# ==================================================
# 1. CREATE TRIP
# ==================================================

@router.post(
    "",
    response_model=TripResponse,
    status_code=status.HTTP_201_CREATED
)
def create_trip(
    trip_data: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.create_trip(
        db=db,
        user_id=current_user.id,
        trip_data=trip_data
    )


# ==================================================
# 2. GET ALL USER TRIPS
# ==================================================

@router.get(
    "",
    response_model=list[TripResponse]
)
def get_user_trips(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.get_user_trips(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )


# ==================================================
# 3. GET TRIP DETAILS
# ==================================================

@router.get(
    "/{trip_id}",
    response_model=TripDetailResponse
)
def get_trip_details(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    trip = trip_service.get_trip_by_id(
        db=db,
        trip_id=trip_id,
        user_id=current_user.id
    )

    # Return itinerary activities in day-wise order
    result = TripDetailResponse.model_validate(trip)

    result.itineraries.sort(
        key=lambda activity: (
            activity.day_number,
            activity.activity_order
        )
    )

    return result


# ==================================================
# 4. UPDATE TRIP
# ==================================================

@router.patch(
    "/{trip_id}",
    response_model=TripResponse
)
def update_trip(
    trip_id: int,
    trip_data: TripUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.update_trip(
        db=db,
        trip_id=trip_id,
        user_id=current_user.id,
        trip_data=trip_data
    )


# ==================================================
# 5. DELETE TRIP
# ==================================================

@router.delete("/{trip_id}")
def delete_trip(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.delete_trip(
        db=db,
        trip_id=trip_id,
        user_id=current_user.id
    )
