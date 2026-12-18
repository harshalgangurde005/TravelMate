

import logging

from app.workflows.state import (
    create_initial_state,
    update_requirements
)

from app.workflows.graph import get_travel_workflow

from app.workflows.routing import MAX_AGENT_ITERATIONS

from app.services.memory_service import (
    validate_session_id,
    load_workflow_memory,
    save_workflow_memory,
    restore_messages
)

logger = logging.getLogger(__name__)

GRAPH_RECURSION_LIMIT = 25

# Execute complete travel workflow

def run_travel_workflow(
    user_id: int,
    question: str,
    session_id: str | None = None
) -> dict:

    if session_id is not None:

        session_id = validate_session_id(
            session_id
        )

    initial_state = create_initial_state(
        user_id=user_id,
        question=question,
        session_id=session_id
    )

    memory_loaded = False

    # Restore existing session

    if session_id is not None:

        memory = load_workflow_memory(
            user_id,
            session_id
        )

        if memory is None:

            raise ValueError(
                "Session not found or expired."
            )

        initial_state["requirements"] = (
            update_requirements(
                initial_state["requirements"],
                memory["requirements"]
            )
        )

        initial_state["intent"] = memory.get(
            "intent",
            "unknown"
        )

        previous_messages = restore_messages(
            memory.get("history", [])
        )

        initial_state["messages"] = (
            previous_messages
            + initial_state["messages"]
        )

        memory_loaded = True

    logger.info(
        "Starting travel workflow for user %s",
        user_id
    )

    try:

        workflow = get_travel_workflow()

        result = workflow.invoke(
            initial_state,
            config={
                "recursion_limit":
                    GRAPH_RECURSION_LIMIT
            }
        )

        success = result["status"] == "completed"

        memory_saved = False

        # Save only completed workflow results

        if success:

            memory_saved = save_workflow_memory(
                result
            )

        return {
            "success": success,

            "session_id":
                result["session_id"],

            "question":
                result["question"],

            "intent":
                result["intent"],

            "requirements":
                result["requirements"],

            "response":
                result["final_response"],

            "tools_used": list(dict.fromkeys(
                item["tool"]
                for item in result["tool_results"]
            )),

            "tool_results":
                result["tool_results"],

            "iterations":
                result["iteration_count"],

            "memory_loaded":
                memory_loaded,

            "memory_saved":
                memory_saved,

            "status":
                result["status"],

            "error":
                result["error"]
        }

    except Exception as error:

        logger.error(
            "Travel workflow failed: %s",
            type(error).__name__
        )

        return {
            "success": False,

            "session_id":
                initial_state["session_id"],

            "question":
                initial_state["question"],

            "intent":
                initial_state["intent"],

            "requirements":
                initial_state["requirements"],

            "response": (
                "The travel assistant is temporarily "
                "unable to complete your request. "
                "Please try again."
            ),

            "tools_used": [],
            "tool_results": [],
            "iterations": None,

            "memory_loaded":
                memory_loaded,

            "memory_saved": False,

            "status": "failed",

            "error": "Workflow execution failed."
        }

# Return workflow configuration

def get_workflow_info() -> dict:

    workflow = get_travel_workflow()

    return {
        "name": "TravelMate AI Workflow",

        "framework": "LangGraph",

        "nodes": list(
            workflow.get_graph().nodes.keys()
        ),

        "max_agent_iterations":
            MAX_AGENT_ITERATIONS,

        "recursion_limit":
            GRAPH_RECURSION_LIMIT,

        "memory_enabled": True,

        "memory_backend": "Redis"
    }


# ==================================================
# MULTI-AGENT WORKFLOW SERVICE
# ==================================================

from app.workflows.multi_agent_state import (
    create_multi_agent_state,
    MAX_AGENT_EXECUTIONS
)

from app.workflows.multi_agent_graph import (
    invoke_multi_agent_workflow,
    get_multi_agent_workflow,
    GRAPH_RECURSION_LIMIT as MULTI_AGENT_RECURSION_LIMIT
)

from app.services.memory_service import (
    load_multi_agent_memory,
    save_multi_agent_memory
)

from app.agents.agent_registry import (
    get_available_agents
)

from app.schemas import MultiAgentChatResponse

# --------------------------------------------------
# Multi-Agent Service Exceptions
# --------------------------------------------------

class MultiAgentSessionNotFoundError(Exception):
    pass

# --------------------------------------------------
# Execute Multi-Agent Workflow
# --------------------------------------------------

def run_multi_agent_workflow(
    user_id: int,
    question: str,
    session_id: str | None = None
):

    if user_id <= 0:
        raise ValueError("Invalid user ID")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty")

    if len(question) > 2000:
        raise ValueError("Question is too long")

    memory_loaded = False
    memory_saved = False
    memory = None

    # ----------------------------------------------
    # 1. Load existing session
    # ----------------------------------------------

    if session_id is not None:

        session_id = str(
            validate_session_id(session_id)
        )

        memory = load_multi_agent_memory(
            user_id,
            session_id
        )

        if memory is None:

            raise MultiAgentSessionNotFoundError(
                "Multi-agent session not found"
            )

        memory_loaded = True

    # ----------------------------------------------
    # 2. Initialize multi-agent state
    # ----------------------------------------------

    state = create_multi_agent_state(
        user_id=user_id,
        question=question,
        session_id=session_id
    )

    # ----------------------------------------------
    # 3. Restore previous conversation
    # ----------------------------------------------

    if memory_loaded:

        state["requirements"] = update_requirements(
            state["requirements"],
            memory.get("requirements", {})
        )

        previous_messages = restore_messages(
            memory.get("history", [])
        )

        state["messages"] = (
            previous_messages + state["messages"]
        )

        state["intent"] = memory.get(
            "intent",
            "unknown"
        )

    # ----------------------------------------------
    # 4. Execute LangGraph workflow
    # ----------------------------------------------

    try:

        result = invoke_multi_agent_workflow(
            state
        )

    except Exception:

        logger.exception(
            "Multi-agent workflow execution failed"
        )

        result = {
            **state,
            "status": "failed",
            "error": "Multi-agent workflow execution failed.",
            "final_response": (
                "Unable to process your travel request. "
                "Please try again later."
            )
        }

    # ----------------------------------------------
    # 5. Determine workflow status
    # ----------------------------------------------

    status = result.get(
        "status",
        "failed"
    )

    if status not in (
        "completed",
        "needs_input",
        "failed"
    ):

        status = "failed"

        result["status"] = status

        result["error"] = (
            "Workflow ended in an unexpected state."
        )

    success = status in (
        "completed",
        "needs_input"
    )

    # ----------------------------------------------
    # 6. Prepare API response
    # ----------------------------------------------

    response = MultiAgentChatResponse(
        success=success,

        session_id=result.get(
            "session_id",
            state["session_id"]
        ),

        question=question,

        intent=result.get(
            "intent",
            "unknown"
        ),

        requirements=result.get(
            "requirements",
            state["requirements"]
        ),

        response=(
            result.get("final_response")
            or "Unable to generate a response."
        ),

        completed_agents=result.get(
            "completed_agents", []
        ),

        failed_agents=result.get(
            "failed_agents", []
        ),

        agent_results=result.get(
            "agent_results", {}
        ),

        execution_history=result.get(
            "execution_history", []
        ),

        agent_execution_count=result.get(
            "agent_execution_count", 0
        ),

        tools_used=result.get(
            "tools_used", []
        ),

        sources=result.get(
            "sources", []
        ),

        memory_loaded=memory_loaded,

        memory_saved=False,

        status=status,

        error=result.get("error")
    )

    # ----------------------------------------------
    # 7. Save successful conversation
    # ----------------------------------------------

    if success:

        try:

            memory_saved = save_multi_agent_memory(
                result
            )

        except Exception:

            logger.exception(
                "Unable to save multi-agent memory"
            )

            memory_saved = False

    response.memory_saved = bool(memory_saved)

    # ----------------------------------------------
    # 8. Return JSON-compatible response
    # ----------------------------------------------

    return response.model_dump(
        mode="json"
    )

# --------------------------------------------------
# Get Multi-Agent Workflow Information
# --------------------------------------------------

def get_multi_agent_workflow_info():

    available_agents = get_available_agents()

    workflow = get_multi_agent_workflow()

    nodes = [
        name
        for name in workflow.nodes.keys()
        if not name.startswith("__")
    ]

    return {
        "name": "TravelMate Multi-Agent Workflow",

        "framework": "LangGraph",

        "supervisor": "SupervisorAgent",

        "available_agents": available_agents,

        "total_agents": len(available_agents) + 1,

        "nodes": nodes,

        "max_agent_executions": MAX_AGENT_EXECUTIONS,

        "recursion_limit": MULTI_AGENT_RECURSION_LIMIT,

        "memory_enabled": True,

        "memory_backend": "Redis"
    }