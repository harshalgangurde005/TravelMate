
# ============================================================
# app/tools/budget_tools.py
# ============================================================

import math

from langchain_core.tools import tool

@tool
def calculate_trip_budget(
    travelers: int,
    days: int,
    hotel_per_night: float,
    food_per_person_per_day: float,
    transport_per_person: float,
    activities_per_person: float,
    rooms: int = 1,
    budget: float = 0,
    miscellaneous: float = 0
) -> dict:

    """Calculate estimated total trip expenses in INR.

    Hotel cost is per room per night.
    Transport cost is per person for the entire trip.
    Activity cost is per person for the entire trip.
    Miscellaneous is a total group expense.
    Budget is the total available group budget.
    Assumes nights equal days minus one."""

    if travelers < 1:
        raise ValueError(
            "Travelers must be at least 1."
        )

    if days < 1:
        raise ValueError(
            "Days must be at least 1."
        )

    if rooms < 1:
        raise ValueError(
            "Rooms must be at least 1."
        )

    costs = [
        hotel_per_night,
        food_per_person_per_day,
        transport_per_person,
        activities_per_person,
        budget,
        miscellaneous
    ]

    if any(
        not math.isfinite(cost) or cost < 0
        for cost in costs
    ):
        raise ValueError(
            "Costs must be finite and non-negative."
        )

    nights = max(days - 1, 0)

    hotel_cost = hotel_per_night * nights * rooms

    food_cost = (
        food_per_person_per_day * travelers * days
    )

    transport_cost = (
        transport_per_person * travelers
    )

    activities_cost = (
        activities_per_person * travelers
    )

    total_cost = (
        hotel_cost
        + food_cost
        + transport_cost
        + activities_cost
        + miscellaneous
    )

    return {
        "travelers": travelers,
        "days": days,
        "nights": nights,
        "rooms": rooms,
        "hotel_cost": round(hotel_cost, 2),
        "food_cost": round(food_cost, 2),
        "transport_cost": round(transport_cost, 2),
        "activities_cost": round(activities_cost, 2),
        "miscellaneous": round(miscellaneous, 2),
        "total_estimated_cost": round(total_cost, 2),
        "cost_per_person": round(
            total_cost / travelers, 2
        ),
        "available_budget": budget if budget > 0 else None,
        "remaining_budget": (
            round(budget - total_cost, 2)
            if budget > 0 else None
        ),
        "within_budget": (
            total_cost <= budget
            if budget > 0 else None
        ),
        "currency": "INR",
        "note": "Estimate based on supplied costs."
    }


# ============================================================
# app/tools/destination_tools.py
# ============================================================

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


# ============================================================
# app/tools/knowledge_tools.py
# ============================================================

from langchain_core.tools import tool

from app.rag.retriever import retrieve_context
from app.services.rag_service import generate_rag_response

@tool
def search_travel_knowledge(
    question: str,
    top_k: int = 4
) -> dict:

    """Search the FAISS travel knowledge base for
    destination information, accommodation,
    transportation and travel tips."""

    return retrieve_context(
        query=question,
        top_k=top_k
    )

@tool
def get_travel_advice(
    question: str,
    top_k: int = 4
) -> dict:

    """Generate travel advice using retrieved knowledge
    and Gemini. Does not provide live prices or
    confirmed booking availability."""

    return generate_rag_response(
        question=question,
        top_k=top_k
    )


# ============================================================
# app/tools/travel_tools.py
# ============================================================

TRAVEL_TOOLS = [
    search_destinations,
    get_destination_details,
    get_visiting_places,
    search_travel_knowledge,
    get_travel_advice,
    calculate_trip_budget
]

def get_travel_tools():

    """Return all available travel tools."""

    return list(TRAVEL_TOOLS)

def get_tool_names() -> list[str]:

    """Return names of all available tools."""

    return [
        travel_tool.name
        for travel_tool in TRAVEL_TOOLS
    ]

def get_tool_by_name(name: str):

    """Find a travel tool by its name."""

    for travel_tool in TRAVEL_TOOLS:

        if travel_tool.name == name:
            return travel_tool

    raise ValueError(f"Tool not found: {name}")
