
from app.agents.destination_agent import (
    DestinationAgent
)

from app.agents.research_agent import (
    ResearchAgent
)

from app.agents.itinerary_agent import (
    ItineraryAgent
)

from app.workflows.multi_agent_state import (
    create_multi_agent_state,
    store_agent_result
)


def main():

    state = create_multi_agent_state(

        user_id=1,

        question="Plan a four-day Manali trip",

        requirements={

            "destination": "Manali",

            "days": 4,

            "travelers": 2,

            "budget": 25000,

            "month": "December",

            "interests": [
                "Nature",
                "Sightseeing"
            ]
        }
    )

    state["status"] = "processing"

    # Destination Agent

    print("\n--- DESTINATION AGENT ---")

    state["current_task"] = (
        "Retrieve Manali destination records."
    )

    destination = DestinationAgent().run(
        state
    )

    state.update(
        store_agent_result(state, destination)
    )

    assert destination.success, destination.error

    state["destination_results"] = (
        destination.data.get("destinations", [])
    )

    assert state["destination_results"]

    # Research Agent

    print("\n--- RESEARCH AGENT ---")

    state["current_task"] = (
        "Retrieve Manali attractions and "
        "relevant RAG travel knowledge."
    )

    research = ResearchAgent().run(
        state
    )

    state.update(
        store_agent_result(state, research)
    )

    assert research.success, research.error

    state["research_result"] = research.response

    state["retrieved_context"] = (
        research.data.get("retrieved_context", "")
    )

    assert research.data.get("visiting_places")

    assert state["sources"]

    # Itinerary Agent

    print("\n--- ITINERARY AGENT ---")

    state["current_task"] = (
        "Create a four-day local Manali itinerary "
        "using the previous destination and "
        "research results. Clearly label costs "
        "and exclude unspecified long-distance travel."
    )

    itinerary = ItineraryAgent().run(
        state
    )

    state.update(
        store_agent_result(state, itinerary)
    )

    assert itinerary.success, itinerary.error

    state["itinerary_result"] = itinerary.response

    structured = itinerary.data["itinerary"]

    # Verify final shared state

    assert state["agent_execution_count"] == 3

    assert state["completed_agents"] == [

        "destination",

        "research",

        "itinerary"
    ]

    assert len(structured["days"]) == 4

    print("\n--- FINAL SHARED STATE ---")

    print(
        "Completed agents:",
        state["completed_agents"]
    )

    print(
        "Execution count:",
        state["agent_execution_count"]
    )

    print(
        "Total itinerary days:",
        structured["total_days"]
    )

    print(
        "Total activities:",
        itinerary.data["total_activities"]
    )

    print(
        "Estimated cost:",
        itinerary.data["estimated_cost"]
    )

    print(
        "Sources:",
        state["sources"]
    )

    print("\n--- DAY-BY-DAY ITINERARY ---")

    for day in structured["days"]:

        print(
            "\nDay",
            day["day_number"],
            "-",
            day["title"]
        )

        for activity in day["activities"]:

            print(

                activity["period"],

                ":",

                activity["title"]
            )

    print("\nThree-agent integration test passed.")


if __name__ == "__main__":

    main()
