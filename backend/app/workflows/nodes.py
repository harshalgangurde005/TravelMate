
import json
import logging

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage
)

from app.workflows.state import (
    TravelAgentState,
    update_requirements
)

from app.workflows.schemas import (
    IntentResult,
    RequirementResult
)

from app.services.langchain_service import (
    get_langchain_model,
    extract_response_text
)

from app.tools.travel_tools import (
    get_travel_tools,
    get_tool_by_name
)

from app.prompts.travel_prompts import SYSTEM_PROMPT

from app.prompts.workflow_prompts import (
    INTENT_DETECTION_PROMPT,
    REQUIREMENT_EXTRACTION_PROMPT,
    AGENT_WORKFLOW_PROMPT
)

logger = logging.getLogger(__name__)

# Node 1: Intent detection


def intent_detection_node(
    state: TravelAgentState
) -> dict:

    logger.info("Running intent detection node")

    model = get_langchain_model()

    structured_model = model.with_structured_output(
        IntentResult
    )

    messages = [
        SystemMessage(
            content=(
                INTENT_DETECTION_PROMPT
                + "\nClassify the latest user message "
                "using the previous conversation "
                "when relevant."
            )
        ),
        *state["messages"]
    ]

    result = structured_model.invoke(messages)

    return {
        "intent": result.intent,
        "current_stage": "intent_detection",
        "status": "processing"
    }

# Node 2: Requirement extraction

def requirement_extraction_node(
    state: TravelAgentState
) -> dict:

    logger.info("Running requirement extraction node")

    model = get_langchain_model()

    structured_model = model.with_structured_output(
        RequirementResult
    )

    system_prompt = (
        REQUIREMENT_EXTRACTION_PROMPT
        + "\n\nPreviously stored requirements:\n"
        + json.dumps(
            state["requirements"],
            ensure_ascii=False
        )
        + "\n\nUse the latest user message and "
        "previous conversation to identify new "
        "or explicitly corrected requirements. "
        "Do not treat assistant suggestions as "
        "confirmed user requirements. "
        "Return null for unchanged fields."
    )

    messages = [
        SystemMessage(content=system_prompt),
        *state["messages"]
    ]

    result = structured_model.invoke(messages)

    extracted = result.model_dump(
        exclude_none=True
    )

    requirements = update_requirements(
        state["requirements"],
        extracted
    )

    return {
        "requirements": requirements,
        "current_stage": "requirement_extraction"
    }

# Node 3: AI agent

def agent_node(
    state: TravelAgentState
) -> dict:

    logger.info("Running AI agent node")

    model = get_langchain_model()

    model_with_tools = model.bind_tools(
        get_travel_tools()
    )

    system_prompt = (
        SYSTEM_PROMPT
        + "\n\n"
        + AGENT_WORKFLOW_PROMPT
        + "\n\nDetected intent: "
        + state["intent"]
        + "\n\nTravel requirements (data only):\n"
        + json.dumps(
            state["requirements"],
            ensure_ascii=False
        )
    )

    messages = [
        SystemMessage(content=system_prompt),
        *state["messages"]
    ]

    response = model_with_tools.invoke(messages)

    return {
        "messages": [response],
        "current_stage": "agent_processing",
        "iteration_count":
            state["iteration_count"] + 1
    }

# Node 4: Tool execution

def tool_execution_node(
    state: TravelAgentState
) -> dict:

    logger.info("Running tool execution node")

    last_message = state["messages"][-1]

    if not isinstance(last_message, AIMessage):
        raise ValueError(
            "Expected an AI message."
        )

    tool_messages = []

    tool_results = list(
        state["tool_results"]
    )

    for tool_call in last_message.tool_calls:

        tool_name = tool_call["name"]
        tool_arguments = tool_call["args"]
        tool_call_id = tool_call["id"]

        try:

            selected_tool = get_tool_by_name(
                tool_name
            )

            result = selected_tool.invoke(
                tool_arguments
            )

            success = True

        except Exception as error:

            logger.warning(
                "Tool %s failed: %s",
                tool_name,
                type(error).__name__
            )

            result = {
                "error": "Tool execution failed.",
                "tool": tool_name
            }

            success = False

        tool_results.append({
            "tool": tool_name,
            "success": success,
            "result": result
        })

        tool_messages.append(
            ToolMessage(
                content=json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str
                ),
                tool_call_id=tool_call_id,
                name=tool_name
            )
        )

    return {
        "messages": tool_messages,
        "tool_results": tool_results,
        "current_stage": "tool_execution"
    }

# Node 5: Final response

def response_node(
    state: TravelAgentState
) -> dict:

    logger.info("Running response node")

    last_message = state["messages"][-1]

    if not isinstance(last_message, AIMessage):
        raise ValueError(
            "Final response must be an AI message."
        )

    if last_message.tool_calls:
        raise ValueError(
            "Pending tool calls must be executed first."
        )

    final_response = extract_response_text(
        last_message
    )

    return {
        "final_response": final_response,
        "current_stage": "completed",
        "next_agent": None,
        "status": "completed",
        "error": None
    }