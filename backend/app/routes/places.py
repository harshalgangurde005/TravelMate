
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import PlaceResponse
from app.services import destination_service


router = APIRouter(
    prefix="/places",
    tags=["Tourist Places"]
)


# Get tourist place details
@router.get(
    "/{place_id}",
    response_model=PlaceResponse
)
def get_place(
    place_id: int,
    db: Session = Depends(get_db)
):

    place = destination_service.get_place_by_id(
        db,
        place_id
    )

    if place is None:

        raise HTTPException(
            status_code=404,
            detail="Tourist place not found"
        )

    return place
