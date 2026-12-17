
from langchain_core.tools import tool

from app.database import SessionLocal
from app.models import Destination, Place

@tool
def search_destinations(
    name: str = "",
    category: str = "",
    month: str = "",
    budget: float = 0,
    days: int = 0
) -> list[dict]:

    """Search destinations by name, category, month,
    per-person local budget in INR and available days.
    Budget excludes transport to the destination.
    Use zero to omit budget or days filters."""

    if budget < 0 or days < 0:
        raise ValueError(
            "Budget and days cannot be negative."
        )

    with SessionLocal() as db:

        query = db.query(Destination)

        if name.strip():
            query = query.filter(
                Destination.name.ilike(f"%{name.strip()}%")
            )

        if category.strip():
            query = query.filter(
                Destination.category.ilike(
                    f"%{category.strip()}%"
                )
            )

        if budget > 0:
            query = query.filter(
                Destination.min_budget <= budget
            )

        if days > 0:
            query = query.filter(
                Destination.recommended_days <= days
            )

        destinations = query.order_by(
            Destination.id
        ).all()

        results = []

        for destination in destinations:

            best_months = [
                value.strip().lower()
                for value in
                (destination.best_months or "").split(",")
            ]

            if month.strip():
                if month.strip().lower() not in best_months:
                    continue

            results.append({
                "id": destination.id,
                "name": destination.name,
                "state": destination.state,
                "category": destination.category,
                "description": destination.description,
                "best_months": destination.best_months,
                "min_budget": destination.min_budget,
                "max_budget": destination.max_budget,
                "recommended_days":
                    destination.recommended_days,
                "budget_unit": "INR per person"
            })

        return results[:20]

@tool
def get_destination_details(
    destination_id: int
) -> dict:

    """Get detailed information about a destination
    using its database ID."""

    with SessionLocal() as db:

        destination = db.query(Destination).filter(
            Destination.id == destination_id
        ).first()

        if not destination:
            return {
                "success": False,
                "message": "Destination not found."
            }

        return {
            "success": True,
            "id": destination.id,
            "name": destination.name,
            "state": destination.state,
            "country": destination.country,
            "description": destination.description,
            "category": destination.category,
            "best_months": destination.best_months,
            "min_budget": destination.min_budget,
            "max_budget": destination.max_budget,
            "budget_unit": "INR per person",
            "recommended_days":
                destination.recommended_days,
            "latitude": destination.latitude,
            "longitude": destination.longitude,
            "image_url": destination.image_url
        }

@tool
def get_visiting_places(
    destination_id: int
) -> list[dict]:

    """Get tourist attractions, coordinates, estimated
    entry fees and visiting information for a destination."""

    with SessionLocal() as db:

        places = db.query(Place).filter(
            Place.destination_id == destination_id
        ).order_by(Place.id).all()

        results = []

        for place in places:

            results.append({
                "id": place.id,
                "name": place.name,
                "description": place.description,
                "category": place.category,
                "latitude": place.latitude,
                "longitude": place.longitude,
                "entry_fee": place.entry_fee,
                "visiting_hours": place.visiting_hours,
                "recommended_hours":
                    place.recommended_hours,
                "image_url": place.image_url
            })

        return results