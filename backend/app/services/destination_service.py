import hashlib
import json
import logging

from sqlalchemy.orm import Session, selectinload
from sqlalchemy import or_, func

from app.models import Destination, Place
from app.schemas import DestinationResponse

from app.services.cache_service import (
    get_cache,
    set_cache,
    delete_cache
)


logger = logging.getLogger(__name__)


# Generate a unique cache key
def generate_cache_key(prefix, filters):

    filter_string = json.dumps(
        filters,
        sort_keys=True
    )

    hash_value = hashlib.sha256(
        filter_string.encode()
    ).hexdigest()

    return f"travelmate:destinations:{prefix}:{hash_value}"


# Get all destinations
def get_all_destinations(
    db: Session,
    skip: int = 0,
    limit: int = 100
):

    cache_key = generate_cache_key(
        "all",
        {
            "skip": skip,
            "limit": limit
        }
    )

    cached_data = get_cache(cache_key)

    if cached_data is not None:

        logger.info("Destination cache HIT")

        return cached_data

    logger.info("Destination cache MISS")

    destinations = (
        db.query(Destination)
        .order_by(Destination.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    result = [
        DestinationResponse.model_validate(
            destination
        ).model_dump(mode="json")

        for destination in destinations
    ]

    set_cache(cache_key, result)

    return result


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


# Search destinations with filters
def search_destinations(
    db: Session,
    name=None,
    state=None,
    category=None,
    budget=None,
    month=None,
    days=None,
    skip=0,
    limit=100
):

    filters = {
        "name": name,
        "state": state,
        "category": category,
        "budget": budget,
        "month": month,
        "days": days,
        "skip": skip,
        "limit": limit
    }

    cache_key = generate_cache_key(
        "search",
        filters
    )

    cached_data = get_cache(cache_key)

    if cached_data is not None:

        logger.info("Destination search cache HIT")

        return cached_data

    logger.info("Destination search cache MISS")

    query = db.query(Destination)

    if name:

        query = query.filter(
            or_(
                Destination.name.ilike(f"%{name}%"),
                Destination.description.ilike(
                    f"%{name}%"
                )
            )
        )

    if state:

        query = query.filter(
            Destination.state.ilike(f"%{state}%")
        )

    if category:

        query = query.filter(
            Destination.category.ilike(
                f"%{category}%"
            )
        )

    if budget is not None:

        query = query.filter(
            Destination.min_budget <= budget
        )

    if month:

        normalized_month = month.strip().lower()

        months = func.concat(
            ",",
            func.replace(
                func.lower(Destination.best_months),
                " ",
                ""
            ),
            ","
        )

        query = query.filter(
            months.contains(
                f",{normalized_month},",
                autoescape=True
            )
        )

    if days is not None:

        query = query.filter(
            Destination.recommended_days <= days
        )

    destinations = (
        query
        .order_by(Destination.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    result = [
        DestinationResponse.model_validate(
            destination
        ).model_dump(mode="json")

        for destination in destinations
    ]

    set_cache(cache_key, result)

    return result


# Get all places of a destination
def get_destination_places(
    db: Session,
    destination_id: int
):

    return (
        db.query(Place)
        .filter(
            Place.destination_id == destination_id
        )
        .order_by(Place.id)
        .all()
    )


# Get place by ID
def get_place_by_id(
    db: Session,
    place_id: int
):

    return (
        db.query(Place)
        .filter(Place.id == place_id)
        .first()
    )