
from typing import Annotated, Literal
from typing_extensions import TypedDict

from uuid import uuid4

from langchain_core.messages import (
    BaseMessage,
    HumanMessage
)

from langgraph.graph.message import add_messages

from app.workflows.state import (
    TravelRequirements,
    TravelIntent,
    create_empty_requirements,
    update_requirements
)

from app.workflows.multi_agent_schemas import (
    AgentName,
    AgentResult
)

# Overall workflow status

WorkflowStatus = Literal[
    "pending",
    "processing",
    "completed",
    "failed",
    "needs_input"
]

# Maximum number of specialized agent executions

MAX_AGENT_EXECUTIONS = 10

# Shared multi-agent state

class MultiAgentState(TypedDict):

    # User and session information

    user_id: int
    session_id: str

    # Conversation information

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    question: str

    intent: TravelIntent

    requirements: TravelRequirements

    # Supervisor information

    goal: str

    execution_plan: list[dict]

    next_agent: str | None

    current_agent: AgentName | None

    current_task: str

    supervisor_reason: str

    # Agent execution tracking

    completed_agents: list[AgentName]

    failed_agents: list[AgentName]

    execution_history: list[dict]

    agent_execution_count: int

    # Individual agent results

    agent_results: dict[str, dict]

    destination_results: list[dict]

    research_result: str | None

    itinerary_result: str | None

    comparison_result: str | None

    booking_result: str | None

    budget_result: dict | None

    # RAG and tool information

    retrieved_context: str

    sources: list[dict]

    tools_used: list[str]

    # Final workflow information

    current_stage: str

    final_response: str | None

    status: WorkflowStatus

    error: str | None

# Create initial multi-agent state

def create_multi_agent_state(
    user_id: int,
    question: str,
    session_id: str | None = None,
    requirements: dict | None = None
) -> MultiAgentState:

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

    travel_requirements = (
        create_empty_requirements()
    )

    if requirements is not None:

        travel_requirements = update_requirements(
            travel_requirements,
            requirements
        )

    return {

        "user_id": user_id,

        "session_id": session_id,

        "messages": [
            HumanMessage(content=question)
        ],

        "question": question,

        "intent": "unknown",

        "requirements": travel_requirements,

        "goal": "",

        "execution_plan": [],

        "next_agent": None,

        "current_agent": None,

        "current_task": "",

        "supervisor_reason": "",

        "completed_agents": [],

        "failed_agents": [],

        "execution_history": [],

        "agent_execution_count": 0,

        "agent_results": {},

        "destination_results": [],

        "research_result": None,

        "itinerary_result": None,

        "comparison_result": None,

        "booking_result": None,

        "budget_result": None,

        "retrieved_context": "",

        "sources": [],

        "tools_used": [],

        "current_stage": "requirements",

        "final_response": None,

        "status": "pending",

        "error": None
    }

# Prepare state updates from an agent result

def store_agent_result(
    state: MultiAgentState,
    result: AgentResult
) -> dict:

    agent = result.agent

    agent_results = dict(
        state["agent_results"]
    )

    agent_results[agent] = result.model_dump(
        mode="json"
    )

    completed_agents = list(
        state["completed_agents"]
    )

    failed_agents = list(
        state["failed_agents"]
    )

    # Track the latest outcome of each agent

    if result.success and result.status == "completed":

        if agent not in completed_agents:

            completed_agents.append(agent)

        if agent in failed_agents:

            failed_agents.remove(agent)

    elif result.status == "failed":

        if agent not in failed_agents:

            failed_agents.append(agent)

        if agent in completed_agents:

            completed_agents.remove(agent)

    else:

        if agent in completed_agents:

            completed_agents.remove(agent)

        if agent in failed_agents:

            failed_agents.remove(agent)

    # Combine unique tool names

    tools_used = list(dict.fromkeys(
        state["tools_used"] + result.tools_used
    ))

    # Combine unique RAG sources

    sources = list(state["sources"])

    existing_sources = {
        (item["title"], item["source"])
        for item in sources
    }

    for source in result.sources:

        source_key = (
            source.title,
            source.source
        )

        if source_key not in existing_sources:

            sources.append(
                source.model_dump()
            )

            existing_sources.add(source_key)

    return {

        "agent_results": agent_results,

        "completed_agents": completed_agents,

        "failed_agents": failed_agents,

        "tools_used": tools_used,

        "sources": sources,

        "current_agent": agent,

        "agent_execution_count":
            state["agent_execution_count"] + 1
    }

# Check agent execution limit

def can_execute_agent(
    state: MultiAgentState
) -> bool:

    if state["status"] in [
        "completed",
        "failed",
        "needs_input"
    ]:

        return False

    return (
        state["agent_execution_count"]
        < MAX_AGENT_EXECUTIONS
    )