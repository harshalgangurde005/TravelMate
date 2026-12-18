
import json

from app.agents.base_agent import BaseAgent

from app.workflows.multi_agent_state import (
    MultiAgentState
)

from app.workflows.multi_agent_schemas import (
    AgentResult
)


class DestinationAgent(BaseAgent):

    # Initialize Destination Agent

    def __init__(self):

        super().__init__(

            name="destination",

            tool_names=[
                "search_destinations",
                "get_destination_details"
            ]
        )


    # Calculate available budget per person

    def get_per_person_budget(
        self,
        state: MultiAgentState
    ) -> float | None:

        requirements = state["requirements"]

        budget = requirements.get("budget")

        travelers = requirements.get("travelers")

        if budget is None or travelers is None:

            return None

        if travelers <= 0 or budget < 0:

            return None

        return round(
            budget / travelers,
            2
        )


    # Prepare destination-specific context

    def build_context(
        self,
        state: MultiAgentState
    ) -> str:

        context = json.loads(
            super().build_context(state)
        )

        context["destination_preferences"] = {

            "origin":
                state["requirements"].get("origin"),

            "destination":
                state["requirements"].get("destination"),

            "month":
                state["requirements"].get("month"),

            "days":
                state["requirements"].get("days"),

            "travelers":
                state["requirements"].get("travelers"),

            "total_budget":
                state["requirements"].get("budget"),

            "per_person_budget":
                self.get_per_person_budget(state),

            "interests":
                state["requirements"].get("interests", []),

            "travel_mode":
                state["requirements"].get("travel_mode")
        }

        context["budget_instructions"] = (

            "Database destination budgets are local "
            "per-person estimates. They exclude "
            "transportation from the origin. "
            "The per-person group budget is an upper "
            "limit, not a guarantee of affordability. "
            "Do not assume missing traveler counts."
        )

        context["search_instructions"] = (

            "Use search_destinations to retrieve "
            "matching destination records. "
            "Use get_destination_details when "
            "additional information is required. "
            "Do not invent destination records. "
            "If no records match, explain the limitation."
        )

        return json.dumps(

            context,

            indent=4,

            ensure_ascii=False,

            default=str
        )


    # Extract destination records from tool results

    def extract_destinations(
        self,
        tool_results: list[dict]
    ) -> list[dict]:

        destinations = {}

        for item in tool_results:

            if not item.get("success"):

                continue

            if item.get("tool") not in [

                "search_destinations",
                "get_destination_details"
            ]:

                continue

            result = item.get("result")

            records = []

            # Handle list-based search results

            if isinstance(result, list):

                records = result

            # Handle dictionary-based tool results

            elif isinstance(result, dict):

                if isinstance(
                    result.get("destinations"),
                    list
                ):

                    records = result["destinations"]

                elif isinstance(
                    result.get("destination"),
                    dict
                ):

                    records = [
                        result["destination"]
                    ]

                elif isinstance(
                    result.get("data"),
                    list
                ):

                    records = result["data"]

                elif isinstance(
                    result.get("data"),
                    dict
                ):

                    records = [result["data"]]

                elif "id" in result and "name" in result:

                    records = [result]

            # Remove duplicate destination records

            for record in records:

                if not isinstance(record, dict):

                    continue

                destination_id = record.get("id")

                destination_name = record.get("name")

                if destination_id is None:

                    continue

                if not destination_name:

                    continue

                existing = destinations.get(
                    destination_id,
                    {}
                )

                destinations[destination_id] = {

                    **existing,

                    **record
                }

        return list(
            destinations.values()
        )


    # Execute Destination Agent

    def run(
        self,
        state: MultiAgentState
    ) -> AgentResult:

        result = super().run(state)

        tool_results = result.data.get(
            "tool_results",
            []
        )

        destination_records = (
            self.extract_destinations(tool_results)
        )

        successful_search = any(

            item.get("success")

            and item.get("tool") in self.tool_names

            for item in tool_results
        )

        # Add structured destination information

        result.data["destinations"] = (
            destination_records
        )

        result.data["total_destinations"] = len(
            destination_records
        )

        result.data["per_person_budget"] = (
            self.get_per_person_budget(state)
        )

        # Prevent unsupported database recommendations

        if result.success and not successful_search:

            return result.model_copy(

                update={

                    "success": False,

                    "status": "failed",

                    "response": (
                        "Unable to retrieve verified "
                        "destination information from "
                        "the available database tools."
                    ),

                    "error": (
                        "No successful destination "
                        "tool execution."
                    )
                }
            )

        # Handle empty destination search results

        if result.success and not destination_records:

            result = result.model_copy(

                update={

                    "response": (
                        "No matching destination records "
                        "were found in the available results. "
                        "Try adjusting your budget, travel "
                        "duration, month or preferences."
                    )
                }
            )

        return result
