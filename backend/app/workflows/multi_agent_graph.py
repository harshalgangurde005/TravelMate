import logging

from datetime import datetime, timezone
from functools import lru_cache

from langgraph.graph import StateGraph, START, END

from app.workflows.multi_agent_state import (
    MultiAgentState,
    create_multi_agent_state,
    store_agent_result,
    can_execute_agent,
    MAX_AGENT_EXECUTIONS
)

from app.workflows.nodes import (
    intent_detection_node,
    requirement_extraction_node
)

from app.agents.agent_registry import (
    get_supervisor_agent,
    execute_agent,
    is_agent_available
)

from app.workflows.schemas import AgentResult

logger = logging.getLogger(__name__)

GRAPH_RECURSION_LIMIT = MAX_AGENT_EXECUTIONS * 2 + 10

# ==================================================
# 1. Requirement Extraction Node
# ==================================================

def requirements_node(state: MultiAgentState) -> dict:

    try:

        intent_update = intent_detection_node(state)

        updated_state = {
            **state,
            **intent_update
        }

        requirement_update = requirement_extraction_node(
            updated_state
        )

        return {
            **intent_update,
            **requirement_update,
            "current_stage": "requirements_completed",
            "status": "processing",
            "error": None
        }

    except Exception:

        logger.exception("Requirement extraction failed")

        return {
            "status": "failed",
            "current_stage": "requirements",
            "error": "Requirement extraction failed.",
            "final_response": (
                "Unable to understand your travel requirements. "
                "Please try again."
            )
        }

# ==================================================
# 2. Supervisor Node
# ==================================================

def supervisor_node(state: MultiAgentState) -> dict:

    supervisor = get_supervisor_agent()

    return supervisor.run(state)

# ==================================================
# 3. Update Specialized Agent Results
# ==================================================

def update_specialized_result(
    result: AgentResult
) -> dict:

    if not result.success:
        return {}

    if result.agent == "destination":

        return {
            "destination_results": result.data.get(
                "destinations", []
            )
        }

    elif result.agent == "research":

        return {
            "research_result": result.response,
            "retrieved_context": result.data.get(
                "retrieved_context", ""
            )
        }

    elif result.agent == "itinerary":

        return {
            "itinerary_result": result.response
        }

    elif result.agent == "comparison":

        return {
            "comparison_result": result.response
        }

    elif result.agent == "booking":

        return {
            "booking_result": result.response
        }

    elif result.agent == "budget":

        return {
            "budget_result": result.data.get(
                "budget_breakdown"
            )
        }

    return {}

# ==================================================
# 4. Specialized Agent Execution Node
# ==================================================

def agent_execution_node(state: MultiAgentState) -> dict:

    agent_name = state.get("next_agent")

    if not can_execute_agent(state):

        return {
            "next_agent": "finish"
        }

    if not agent_name or not is_agent_available(agent_name):

        return {
            "status": "failed",
            "next_agent": "finish",
            "error": "Invalid agent selected.",
            "final_response": (
                "Unable to select the required travel agent."
            )
        }

    if (
        agent_name in state.get("completed_agents", [])
        or agent_name in state.get("failed_agents", [])
    ):

        return {
            "next_agent": "finish"
        }

    started_at = datetime.now(timezone.utc).isoformat()

    try:

        result = execute_agent(agent_name, state)

    except Exception:

        logger.exception(
            "Agent execution failed: %s",
            agent_name
        )

        result = AgentResult(
            agent=agent_name,
            success=False,
            status="failed",
            response="The requested agent could not complete its task.",
            error="Agent execution failed."
        )

    # Store common agent results

    state_update = store_agent_result(state, result)

    # Store specialized agent results

    specialized_update = update_specialized_result(result)

    # Maintain agent execution history

    execution_history = list(
        state.get("execution_history", [])
    )

    execution_history.append({
        "agent": agent_name,
        "task": state.get("current_task", ""),
        "status": result.status,
        "started_at": started_at,
        "completed_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "error": result.error
    })

    updates = {
        **state_update,
        **specialized_update,
        "execution_history": execution_history,
        "current_stage": f"{agent_name}_completed",
        "status": "processing",
        "error": None
    }

    # Ask user for missing information

    if result.status == "needs_input":

        updates.update({
            "status": "needs_input",
            "next_agent": "finish",
            "current_stage": "clarification",
            "final_response": result.response
        })

    return updates

# ==================================================
# 5. Final Response Node
# ==================================================

def final_response_node(state: MultiAgentState) -> dict:

    status = state.get("status")

    if status in ("failed", "needs_input"):

        return {
            "next_agent": "finish",
            "final_response": (
                state.get("final_response")
                or "Unable to complete the request."
            )
        }

    completed_agents = state.get(
        "completed_agents", []
    )

    failed_agents = state.get(
        "failed_agents", []
    )

    # Handle complete agent failure

    if failed_agents and not completed_agents:

        return {
            "status": "failed",
            "next_agent": "finish",
            "current_stage": "failed",
            "error": "All selected agents failed.",
            "final_response": (
                "Unable to complete your travel request. "
                "Please try again later."
            )
        }

    try:

        supervisor = get_supervisor_agent()

        response = supervisor.generate_final_response(
            state
        )

        if not response or not response.strip():

            raise ValueError("Empty final response")

    except Exception:

        logger.exception("Final response generation failed")

        responses = []

        for result in state.get("agent_results", {}).values():

            if result.get("success"):

                text = result.get("response")

                if text:
                    responses.append(text)

        if not responses:

            return {
                "status": "failed",
                "next_agent": "finish",
                "error": "Final response generation failed.",
                "final_response": (
                    "Unable to generate your travel response."
                )
            }

        response = "\n\n".join(responses)

    # Inform the user about partial failures

    if failed_agents:

        response += (
            "\n\nSome requested tasks could not be completed: "
            + ", ".join(failed_agents)
            + "."
        )

    return {
        "final_response": response,
        "status": "completed",
        "current_stage": "completed",
        "next_agent": "finish",
        "error": None
    }

# ==================================================
# 6. Workflow Routing
# ==================================================

def route_after_requirements(
    state: MultiAgentState
) -> str:

    if state.get("status") in ("failed", "needs_input"):

        return "final_response"

    return "supervisor"

def route_after_supervisor(
    state: MultiAgentState
) -> str:

    if state.get("status") in (
        "failed",
        "needs_input",
        "completed"
    ):

        return "final_response"

    next_agent = state.get("next_agent")

    if next_agent in (None, "finish", "clarify"):

        return "final_response"

    if not can_execute_agent(state):

        return "final_response"

    return "execute_agent"

def route_after_agent(
    state: MultiAgentState
) -> str:

    if state.get("status") in (
        "failed",
        "needs_input",
        "completed"
    ):

        return "final_response"

    if state.get("next_agent") == "finish":

        return "final_response"

    if not can_execute_agent(state):

        return "final_response"

    return "supervisor"

# ==================================================
# 7. Build Multi-Agent LangGraph
# ==================================================

@lru_cache(maxsize=1)
def get_multi_agent_workflow():

    workflow = StateGraph(MultiAgentState)

    # Register workflow nodes

    workflow.add_node(
        "requirements",
        requirements_node
    )

    workflow.add_node(
        "supervisor",
        supervisor_node
    )

    workflow.add_node(
        "execute_agent",
        agent_execution_node
    )

    workflow.add_node(
        "final_response",
        final_response_node
    )

    # Starting point

    workflow.add_edge(
        START,
        "requirements"
    )

    # Requirements routing

    workflow.add_conditional_edges(
        "requirements",
        route_after_requirements,
        {
            "supervisor": "supervisor",
            "final_response": "final_response"
        }
    )

    # Supervisor routing

    workflow.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "execute_agent": "execute_agent",
            "final_response": "final_response"
        }
    )

    # Agent execution routing

    workflow.add_conditional_edges(
        "execute_agent",
        route_after_agent,
        {
            "supervisor": "supervisor",
            "final_response": "final_response"
        }
    )

    # Ending point

    workflow.add_edge(
        "final_response",
        END
    )

    return workflow.compile()

# ==================================================
# 8. Execute Multi-Agent Workflow
# ==================================================

def invoke_multi_agent_workflow(
    state: MultiAgentState
) -> dict:

    workflow = get_multi_agent_workflow()

    return workflow.invoke(
        state,
        config={
            "recursion_limit": GRAPH_RECURSION_LIMIT
        }
    )

# ==================================================
# 9. Generate Workflow Diagram
# ==================================================

def get_multi_agent_diagram() -> str:

    workflow = get_multi_agent_workflow()

    return workflow.get_graph().draw_mermaid()