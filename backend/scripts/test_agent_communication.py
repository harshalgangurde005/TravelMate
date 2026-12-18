
from app.agents.destination_agent import (
    DestinationAgent
)

from app.agents.research_agent import (
    ResearchAgent
)

from app.workflows.multi_agent_state import (
    create_multi_agent_state,
    store_agent_result
)


def main():

    # Create shared state

    state = create_multi_agent_state(

        user_id=1,

        question="Research a trip to Manali",

        requirements={

            "origin": "Nashik",

            "destination": "Manali",

            "days": 4,

            "travelers": 2,

            "budget": 25000,

            "month": "December"
        }
    )

    state["status"] = "processing"

    # Execute Destination Agent

    print("\n--- DESTINATION AGENT ---")

    destination_agent = DestinationAgent()

    state["current_task"] = (
        "Retrieve Manali destination information "
        "from the database."
    )

    destination_result = destination_agent.run(
        state
    )

    state.update(
        store_agent_result(
            state,
            destination_result
        )
    )

    if not destination_result.success:

        raise RuntimeError(
            destination_result.error
        )

    state["destination_results"] = (
        destination_result.data.get(
            "destinations", []
        )
    )

    assert state["destination_results"], (
        "No destination records retrieved."
    )

    print(
        "Destinations:",
        state["destination_results"]
    )

    # Execute Research Agent

    print("\n--- RESEARCH AGENT ---")

    research_agent = ResearchAgent()

    state["current_task"] = (
        "Use the available Manali destination "
        "record to retrieve visiting places "
        "and relevant travel knowledge."
    )

    research_result = research_agent.run(
        state
    )

    state.update(
        store_agent_result(
            state,
            research_result
        )
    )

    if not research_result.success:

        raise RuntimeError(
            research_result.error
        )

    state["research_result"] = (
        research_result.response
    )

    state["retrieved_context"] = (
        research_result.data.get(
            "retrieved_context", ""
        )
    )

    # Verify combined results

    print("\n--- SHARED STATE ---")

    print(
        "Completed agents:",
        state["completed_agents"]
    )

    print(
        "Execution count:",
        state["agent_execution_count"]
    )

    print(
        "Visiting places:",
        research_result.data["visiting_places"]
    )

    print(
        "Sources:",
        state["sources"]
    )

    print(
        "Tools used:",
        state["tools_used"]
    )

    print(
        "Research response:",
        state["research_result"]
    )

    # Integration assertions

    assert "destination" in state[
        "completed_agents"
    ]

    assert "research" in state[
        "completed_agents"
    ]

    assert state["agent_execution_count"] == 2

    assert research_result.data[
        "visiting_places"
    ], "No visiting places retrieved."

    assert state["sources"], (
        "No RAG sources retrieved."
    )

    print("\nAgent communication test passed.")


if __name__ == "__main__":

    main()
