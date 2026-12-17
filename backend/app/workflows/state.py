
from typing import TypedDict, Annotated, Literal

from uuid import uuid4

from langchain_core.messages import (
    BaseMessage,
    HumanMessage
)

from langgraph.graph.message import add_messages


# Supported user intents

TravelIntent = Literal[
    "general",
    "destination",
    "research",
    "itinerary",
    "comparison",
    "booking",
    "budget",
    "unknown"
]


# User travel requirements

class TravelRequirements(TypedDict):

    origin: str | None
    destination: str | None
    start_date: str | None
    end_date: str | None
    month: str | None
    days: int | None
    travelers: int | None
    budget: float | None
    interests: list[str]
    travel_mode: str | None


# Shared LangGraph agent state

class TravelAgentState(TypedDict):

    # User and session information

    user_id: int
    session_id: str

    # Conversation messages

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    # User request

    question: str
    intent: TravelIntent

    # Travel requirements

    requirements: TravelRequirements

    # Workflow information

    current_stage: str
    next_agent: str | None
    completed_agents: list[str]
    iteration_count: int

    # Retrieved information

    retrieved_context: str
    sources: list[dict]
    tool_results: list[dict]

    # Agent results

    destination_results: list[dict]
    research_result: str | None
    itinerary_result: str | None
    comparison_result: str | None
    booking_result: str | None
    budget_result: dict | None

    # Final workflow result

    final_response: str | None
    status: str
    error: str | None


# Create empty travel requirements

def create_empty_requirements() -> TravelRequirements:

    return {
        "origin": None,
        "destination": None,
        "start_date": None,
        "end_date": None,
        "month": None,
        "days": None,
        "travelers": None,
        "budget": None,
        "interests": [],
        "travel_mode": None
    }


# Initialize agent state

def create_initial_state(
    user_id: int,
    question: str,
    session_id: str | None = None
) -> TravelAgentState:

    if user_id < 1:
        raise ValueError(
            "User ID must be positive."
        )

    if not question or not question.strip():
        raise ValueError(
            "Question cannot be empty."
        )

    question = question.strip()

    if session_id is None:
        session_id = str(uuid4())

    return {
        "user_id": user_id,
        "session_id": session_id,

        "messages": [
            HumanMessage(content=question)
        ],

        "question": question,
        "intent": "unknown",

        "requirements":
            create_empty_requirements(),

        "current_stage": "requirements",
        "next_agent": None,
        "completed_agents": [],
        "iteration_count": 0,

        "retrieved_context": "",
        "sources": [],
        "tool_results": [],

        "destination_results": [],
        "research_result": None,
        "itinerary_result": None,
        "comparison_result": None,
        "booking_result": None,
        "budget_result": None,

        "final_response": None,
        "status": "pending",
        "error": None
    }


# Merge travel requirements

def update_requirements(
    requirements: TravelRequirements,
    updates: dict
) -> TravelRequirements:

    updated = requirements.copy()

    for key, value in updates.items():

        if key not in updated:
            raise ValueError(
                f"Invalid requirement: {key}"
            )

        if value is not None:
            updated[key] = value

    return updated
