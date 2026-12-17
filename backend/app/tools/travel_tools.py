
from app.tools.destination_tools import (
    search_destinations,
    get_destination_details,
    get_visiting_places
)

from app.tools.knowledge_tools import (
    search_travel_knowledge,
    get_travel_advice
)

from app.tools.budget_tools import (
    calculate_trip_budget
)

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