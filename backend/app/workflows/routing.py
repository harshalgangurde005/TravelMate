
import logging

from typing import Literal

from langchain_core.messages import (
    AIMessage,
    ToolMessage
)

from app.workflows.state import TravelAgentState

logger = logging.getLogger(__name__)

# Maximum number of AI agent executions

MAX_AGENT_ITERATIONS = 5

# Route after AI agent execution

def route_after_agent(
    state: TravelAgentState
) -> Literal["tools", "response", "stop"]:

    if state.get("error") or state.get("status") == "failed":
        return "stop"

    messages = state.get("messages", [])

    if not messages:
        logger.warning("No messages available")
        return "stop"

    last_message = messages[-1]

    if not isinstance(last_message, AIMessage):
        logger.warning("Invalid AI message")
        return "stop"

    # Stop if Gemini returned invalid tool calls

    if last_message.invalid_tool_calls:
        logger.warning("Invalid tool calls detected")
        return "stop"

    # Check whether AI requested tools

    if last_message.tool_calls:

        if state["iteration_count"] >= MAX_AGENT_ITERATIONS:

            logger.warning(
                "Maximum agent iterations reached"
            )

            return "stop"

        logger.info("Routing to tool execution")

        return "tools"

    # AI has finished generating its answer

    logger.info("Routing to final response")

    return "response"

# Route after tool execution

def route_after_tools(
    state: TravelAgentState
) -> Literal["agent", "stop"]:

    if state.get("error") or state.get("status") == "failed":
        return "stop"

    if state["iteration_count"] >= MAX_AGENT_ITERATIONS:
        return "stop"

    messages = state.get("messages", [])

    if not messages:
        return "stop"

    if not isinstance(messages[-1], ToolMessage):
        return "stop"

    logger.info("Returning tool results to AI agent")

    return "agent"

# Safely terminate the workflow

def stop_node(
    state: TravelAgentState
) -> dict:

    logger.warning("Workflow stopped safely")

    if state["iteration_count"] >= MAX_AGENT_ITERATIONS:

        reason = "Maximum agent iterations reached."

        response = (
            "I could not complete your travel request "
            "within the processing limit. "
            "Please try a more specific request."
        )

    else:

        reason = "Workflow could not continue safely."

        response = (
            "I could not complete your travel request. "
            "Please try again."
        )

    return {
        "final_response": response,
        "current_stage": "stopped",
        "next_agent": None,
        "status": "failed",
        "error": reason
    }