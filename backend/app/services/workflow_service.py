

import logging

from app.workflows.state import (
    create_initial_state,
    update_requirements
)

from app.workflows.graph import get_travel_workflow

from app.workflows.routing import MAX_AGENT_ITERATIONS

from app.services.workflow_memory_service import (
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