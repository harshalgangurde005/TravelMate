
from fastapi import (
    APIRouter,
    Depends,
    status
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User

from app.schemas import (
    ItineraryCreate,
    ItineraryResponse
)

from app.services import trip_service


# Create router
router = APIRouter(
    prefix="/trips",
    tags=["Itinerary"]
)


# ==================================================
# 1. ADD ITINERARY ACTIVITY
# ==================================================

@router.post(
    "/{trip_id}/itinerary",
    response_model=ItineraryResponse,
    status_code=status.HTTP_201_CREATED
)
def add_itinerary(
    trip_id: int,
    itinerary_data: ItineraryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.add_itinerary(
        db=db,
        trip_id=trip_id,
        user_id=current_user.id,
        itinerary_data=itinerary_data
    )


# ==================================================
# 2. GET COMPLETE ITINERARY
# ==================================================

@router.get(
    "/{trip_id}/itinerary",
    response_model=list[ItineraryResponse]
)
def get_itinerary(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.get_itinerary(
        db=db,
        trip_id=trip_id,
        user_id=current_user.id
    )


# ==================================================
# 3. DELETE ITINERARY ACTIVITY
# ==================================================

@router.delete(
    "/{trip_id}/itinerary/{itinerary_id}"
)
def delete_itinerary(
    trip_id: int,
    itinerary_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return trip_service.delete_itinerary(
        db=db,
        trip_id=trip_id,
        itinerary_id=itinerary_id,
        user_id=current_user.id
    )
