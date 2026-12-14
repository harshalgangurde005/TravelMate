
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas import (
    DestinationResponse,
    DestinationDetailResponse,
    PlaceResponse
)

from app.services import destination_service


router = APIRouter(
    prefix="/destinations",
    tags=["Destinations"]
)


# Allowed travelling months
TravelMonth = Literal[
    "January", "February", "March",
    "April", "May", "June",
    "July", "August", "September",
    "October", "November", "December"
]


# Get all destinations
@router.get(
    "",
    response_model=list[DestinationResponse]
)
def get_destinations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db)
):

    return destination_service.get_all_destinations(
        db=db,
        skip=skip,
        limit=limit
    )


# Search destinations
@router.get(
    "/search",
    response_model=list[DestinationResponse]
)
def search_destinations(
    name: str | None = None,
    state: str | None = None,
    category: str | None = None,
    budget: int | None = Query(default=None, ge=0),
    month: TravelMonth | None = None,
    days: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db)
):

    return destination_service.search_destinations(
        db=db,
        name=name,
        state=state,
        category=category,
        budget=budget,
        month=month,
        days=days,
        skip=skip,
        limit=limit
    )


# Get destination details
@router.get(
    "/{destination_id}",
    response_model=DestinationDetailResponse
)
def get_destination(
    destination_id: int,
    db: Session = Depends(get_db)
):

    destination = destination_service.get_destination_by_id(
        db,
        destination_id
    )

    if destination is None:

        raise HTTPException(
            status_code=404,
            detail="Destination not found"
        )

    return destination


# Get tourist places of a destination
@router.get(
    "/{destination_id}/places",
    response_model=list[PlaceResponse]
)
def get_places(
    destination_id: int,
    db: Session = Depends(get_db)
):

    destination = destination_service.get_destination_by_id(
        db,
        destination_id
    )

    if destination is None:

        raise HTTPException(
            status_code=404,
            detail="Destination not found"
        )

    return destination_service.get_destination_places(
        db,
        destination_id
    )
