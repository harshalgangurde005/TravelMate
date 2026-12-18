
import json

from app.agents.base_agent import BaseAgent

from app.workflows.multi_agent_state import (
    MultiAgentState
)

from app.workflows.multi_agent_schemas import (
    AgentResult
)


class ResearchAgent(BaseAgent):

    # Initialize Research Agent

    def __init__(self):

        super().__init__(

            name="research",

            tool_names=[
                "search_destinations",
                "get_destination_details",
                "get_visiting_places",
                "search_travel_knowledge",
                "get_travel_advice"
            ]
        )


    # Prepare research-specific context

    def build_context(
        self,
        state: MultiAgentState
    ) -> str:

        context = json.loads(
            super().build_context(state)
        )

        requirements = state["requirements"]

        context["research_requirements"] = {

            "origin": requirements.get("origin"),

            "destination": requirements.get(
                "destination"
            ),

            "month": requirements.get("month"),

            "days": requirements.get("days"),

            "budget": requirements.get("budget"),

            "travelers": requirements.get(
                "travelers"
            ),

            "interests": requirements.get(
                "interests", []
            ),

            "travel_mode": requirements.get(
                "travel_mode"
            )
        }

        # Reuse previous destination agent results

        destination_result = state[
            "agent_results"
        ].get("destination", {})

        context["available_destinations"] = (

            state["destination_results"]

            or destination_result.get(
                "data", {}
            ).get("destinations", [])
        )

        context["existing_sources"] = state[
            "sources"
        ]

        context["research_instructions"] = (

            "Use existing destination records when available. "
            "Search for the destination ID when required. "
            "Retrieve visiting places using get_visiting_places. "
            "Use search_travel_knowledge for relevant RAG information. "
            "Use get_travel_advice only when additional "
            "knowledge-based guidance is needed. "
            "Do not invent facts, sources, prices or schedules. "
            "Clearly explain unavailable information."
        )

        return json.dumps(

            context,

            indent=4,

            ensure_ascii=False,

            default=str
        )


    # Extract visiting places from database tools

    def extract_visiting_places(
        self,
        tool_results: list[dict]
    ) -> list[dict]:

        places = {}

        for item in tool_results:

            if not item.get("success"):

                continue

            if item.get("tool") != "get_visiting_places":

                continue

            result = item.get("result")

            records = []

            # Handle list-based results

            if isinstance(result, list):

                records = result

            # Handle dictionary-based results

            elif isinstance(result, dict):

                if isinstance(
                    result.get("places"), list
                ):

                    records = result["places"]

                elif isinstance(
                    result.get("visiting_places"), list
                ):

                    records = result["visiting_places"]

                elif isinstance(
                    result.get("data"), list
                ):

                    records = result["data"]

            # Remove duplicate places

            for record in records:

                if not isinstance(record, dict):

                    continue

                place_id = record.get("id")

                place_name = record.get("name")

                if place_id is None or not place_name:

                    continue

                existing = places.get(place_id, {})

                places[place_id] = {

                    **existing,

                    **record
                }

        return list(places.values())


    # Extract retrieved RAG context

    def extract_research_context(
        self,
        tool_results: list[dict]
    ) -> str:

        contexts = []

        for item in tool_results:

            if not item.get("success"):

                continue

            if item.get("tool") != "search_travel_knowledge":

                continue

            result = item.get("result")

            if not isinstance(result, dict):

                continue

            context = result.get("context")

            if not isinstance(context, str):

                continue

            context = context.strip()

            if context and context not in contexts:

                contexts.append(context)

        return "\n\n".join(contexts)


    # Extract knowledge-based travel advice

    def extract_travel_advice(
        self,
        tool_results: list[dict]
    ) -> list[str]:

        advice = []

        for item in tool_results:

            if not item.get("success"):

                continue

            if item.get("tool") != "get_travel_advice":

                continue

            result = item.get("result")

            if not isinstance(result, dict):

                continue

            response = result.get("response")

            if isinstance(response, str):

                response = response.strip()

                if response and response not in advice:

                    advice.append(response)

        return advice


    # Check whether research evidence is available

    def has_research_evidence(
        self,
        tool_results: list[dict]
    ) -> bool:

        for item in tool_results:

            if not item.get("success"):

                continue

            result = item.get("result")

            tool_name = item.get("tool")

            # RAG search evidence

            if tool_name == "search_travel_knowledge":

                if isinstance(result, dict):

                    context = result.get("context")

                    if (
                        isinstance(context, str)
                        and context.strip()
                    ):

                        return True

            # RAG-generated advice with sources

            elif tool_name == "get_travel_advice":

                if isinstance(result, dict):

                    if (
                        result.get("response")
                        and result.get("sources")
                    ):

                        return True

            # Database evidence

            elif tool_name in [

                "search_destinations",
                "get_destination_details",
                "get_visiting_places"
            ]:

                if isinstance(result, list) and result:

                    return True

                if isinstance(result, dict):

                    if (
                        result.get("destination")
                        or result.get("destinations")
                        or result.get("places")
                        or result.get("visiting_places")
                        or result.get("data")
                        or (
                            result.get("id") is not None
                            and result.get("name")
                        )
                    ):

                        return True

        return False


    # Execute Research Agent

    def run(
        self,
        state: MultiAgentState
    ) -> AgentResult:

        result = super().run(state)

        tool_results = result.data.get(
            "tool_results", []
        )

        visiting_places = self.extract_visiting_places(
            tool_results
        )

        research_context = self.extract_research_context(
            tool_results
        )

        travel_advice = self.extract_travel_advice(
            tool_results
        )

        has_evidence = self.has_research_evidence(
            tool_results
        )

        # Add structured research information

        result.data["destination"] = state[
            "requirements"
        ].get("destination")

        result.data["visiting_places"] = (
            visiting_places
        )

        result.data["total_places"] = len(
            visiting_places
        )

        result.data["retrieved_context"] = (
            research_context
        )

        result.data["travel_advice"] = (
            travel_advice
        )

        result.data["total_sources"] = len(
            result.sources
        )

        result.data["has_research_evidence"] = (
            has_evidence
        )

        # Prevent unsupported research responses

        if result.success and not has_evidence:

            return result.model_copy(

                update={

                    "success": False,

                    "status": "failed",

                    "response": (
                        "Unable to retrieve sufficient "
                        "travel research information "
                        "from the available database "
                        "and knowledge base."
                    ),

                    "error": (
                        "No supporting research "
                        "evidence retrieved."
                    )
                }
            )

        return result
