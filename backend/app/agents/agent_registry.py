
from functools import lru_cache

from app.agents.base_agent import BaseAgent

from app.agents.supervisor_agent import SupervisorAgent
from app.agents.destination_agent import DestinationAgent
from app.agents.research_agent import ResearchAgent
from app.agents.itinerary_agent import ItineraryAgent
from app.agents.comparison_agent import ComparisonAgent
from app.agents.booking_agent import BookingAgent
from app.agents.budget_agent import BudgetAgent

from app.workflows.multi_agent_state import MultiAgentState

from app.workflows.multi_agent_schemas import AgentResult


# Register all specialized agent classes

AGENT_REGISTRY: dict[str, type[BaseAgent]] = {

    "destination": DestinationAgent,

    "research": ResearchAgent,

    "itinerary": ItineraryAgent,

    "comparison": ComparisonAgent,

    "booking": BookingAgent,

    "budget": BudgetAgent
}


# Agent descriptions

AGENT_DESCRIPTIONS = {

    "destination": (
        "Finds suitable travel destinations "
        "using user preferences and database records."
    ),

    "research": (
        "Researches destinations, attractions "
        "and travel information using database and RAG."
    ),

    "itinerary": (
        "Creates structured day-by-day travel plans."
    ),

    "comparison": (
        "Compares travel destinations and alternatives."
    ),

    "booking": (
        "Collects and validates booking requirements "
        "without performing actual reservations."
    ),

    "budget": (
        "Calculates trip expenses and "
        "provides budget recommendations."
    )
}


# Normalize agent name

def normalize_agent_name(agent_name: str) -> str:

    if not isinstance(agent_name, str):

        raise ValueError(
            "Agent name must be a string."
        )

    name = agent_name.strip().lower()

    if not name:

        raise ValueError(
            "Agent name cannot be empty."
        )

    return name


# Get available agent names

def get_available_agents() -> list[str]:

    return list(
        AGENT_REGISTRY.keys()
    )


# Check whether an agent exists

def is_agent_available(agent_name: str) -> bool:

    try:

        name = normalize_agent_name(
            agent_name
        )

    except ValueError:

        return False

    return name in AGENT_REGISTRY


# Create and cache specialized agent instances

@lru_cache(maxsize=6)
def _get_cached_agent(agent_name: str) -> BaseAgent:

    agent_class = AGENT_REGISTRY[agent_name]

    return agent_class()


# Retrieve an agent by name

def get_agent(agent_name: str) -> BaseAgent:

    name = normalize_agent_name(
        agent_name
    )

    if name not in AGENT_REGISTRY:

        raise ValueError(
            f"Unknown agent: {name}"
        )

    return _get_cached_agent(name)


# Retrieve Supervisor Agent separately

@lru_cache(maxsize=1)
def get_supervisor_agent() -> SupervisorAgent:

    return SupervisorAgent()


# Get information about one agent

def get_agent_info(agent_name: str) -> dict:

    agent = get_agent(agent_name)

    return {

        "name": agent.name,

        "class_name": type(agent).__name__,

        "description": AGENT_DESCRIPTIONS[
            agent.name
        ],

        "tools": list(agent.tool_names),

        "total_tools": len(agent.tool_names)
    }


# Get information about all specialized agents

def get_all_agents_info() -> list[dict]:

    return [

        get_agent_info(name)

        for name in get_available_agents()
    ]


# Get complete registry information

def get_registry_info() -> dict:

    return {

        "supervisor": {

            "name": "supervisor",

            "class_name": "SupervisorAgent",

            "description": (
                "Plans tasks and coordinates "
                "specialized agents."
            )
        },

        "total_specialized_agents": len(
            AGENT_REGISTRY
        ),

        "total_agents": len(
            AGENT_REGISTRY
        ) + 1,

        "available_agents": get_available_agents(),

        "agents": get_all_agents_info()
    }


# Execute a specialized agent dynamically

def execute_agent(
    agent_name: str,
    state: MultiAgentState
) -> AgentResult:

    agent = get_agent(agent_name)

    result = agent.run(state)

    if not isinstance(result, AgentResult):

        raise TypeError(
            "Agent returned an invalid result."
        )

    if result.agent != agent.name:

        raise ValueError(
            "Agent result name does not match "
            "the requested agent."
        )

    return result


# Clear cached instances

def clear_agent_registry_cache() -> None:

    _get_cached_agent.cache_clear()

    get_supervisor_agent.cache_clear()
