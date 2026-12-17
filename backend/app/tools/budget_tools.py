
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