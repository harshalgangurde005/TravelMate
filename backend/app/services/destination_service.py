
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import or_, func

from app.models import Destination, Place


# Get all destinations
def get_all_destinations(
    db: Session,
    skip: int = 0,
    limit: int = 100
):

    return (
        db.query(Destination)
        .order_by(Destination.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get destination by ID
def get_destination_by_id(
    db: Session,
    destination_id: int
):

    return (
        db.query(Destination)
        .options(selectinload(Destination.places))
        .filter(Destination.id == destination_id)
        .first()
    )


# Search and filter destinations
def search_destinations(
    db: Session,
    name: str | None = None,
    state: str | None = None,
    category: str | None = None,
    budget: int | None = None,
    month: str | None = None,
    days: int | None = None,
    skip: int = 0,
    limit: int = 100
):

    query = db.query(Destination)

    # Search by destination name
    if name:

        query = query.filter(
            or_(
                Destination.name.ilike(f"%{name}%"),
                Destination.description.ilike(f"%{name}%")
            )
        )

    # Filter by state
    if state:

        query = query.filter(
            Destination.state.ilike(f"%{state}%")
        )

    # Filter by category
    if category:

        query = query.filter(
            Destination.category.ilike(f"%{category}%")
        )

    # Filter by available budget
    if budget is not None:

        query = query.filter(
            Destination.min_budget <= budget
        )

    # Filter by travelling month
    if month:

        query = query.filter(
            func.concat(
                ",",
                func.lower(Destination.best_months),
                ","
            ).like(f"%,{month.lower()},%")
        )

    # Filter by available trip days
    if days is not None:

        query = query.filter(
            Destination.recommended_days <= days
        )

    return (
        query.order_by(Destination.id)
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get all places belonging to a destination
def get_destination_places(
    db: Session,
    destination_id: int
):

    return (
        db.query(Place)
        .filter(Place.destination_id == destination_id)
        .order_by(Place.id)
        .all()
    )


# Get tourist place by ID
def get_place_by_id(
    db: Session,
    place_id: int
):

    return (
        db.query(Place)
        .filter(Place.id == place_id)
        .first()
    )
