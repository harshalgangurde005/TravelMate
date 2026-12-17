
import logging

from functools import lru_cache

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from app.workflows.state import TravelAgentState

from app.workflows.nodes import (
    intent_detection_node,
    requirement_extraction_node,
    agent_node,
    tool_execution_node,
    response_node
)

from app.workflows.routing import (
    route_after_agent,
    route_after_tools,
    stop_node
)


logger = logging.getLogger(__name__)


# Build and compile the travel workflow

def build_travel_workflow():

    workflow = StateGraph(TravelAgentState)

    # Register workflow nodes

    workflow.add_node(
        "intent_detection",
        intent_detection_node
    )

    workflow.add_node(
        "requirement_extraction",
        requirement_extraction_node
    )

    workflow.add_node(
        "agent",
        agent_node
    )

    workflow.add_node(
        "tools",
        tool_execution_node
    )

    workflow.add_node(
        "response",
        response_node
    )

    workflow.add_node(
        "stop",
        stop_node
    )

    # Define normal workflow edges

    workflow.add_edge(
        START,
        "intent_detection"
    )

    workflow.add_edge(
        "intent_detection",
        "requirement_extraction"
    )

    workflow.add_edge(
        "requirement_extraction",
        "agent"
    )

    # Conditional routing after AI agent

    workflow.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            "response": "response",
            "stop": "stop"
        }
    )

    # Conditional routing after tool execution

    workflow.add_conditional_edges(
        "tools",
        route_after_tools,
        {
            "agent": "agent",
            "stop": "stop"
        }
    )

    # Workflow termination

    workflow.add_edge(
        "response",
        END
    )

    workflow.add_edge(
        "stop",
        END
    )

    # Compile the workflow

    compiled_workflow = workflow.compile()

    logger.info(
        "TravelMate LangGraph workflow compiled"
    )

    return compiled_workflow


# Reuse the compiled workflow

@lru_cache(maxsize=1)
def get_travel_workflow():

    return build_travel_workflow()


# Generate Mermaid workflow diagram

def get_workflow_diagram() -> str:

    workflow = get_travel_workflow()

    return workflow.get_graph().draw_mermaid()
