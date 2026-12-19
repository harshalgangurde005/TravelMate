
import json
import logging

from datetime import datetime
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.agents.base_agent import BaseAgent

from app.services.ai_service import get_langchain_model

from app.workflows.multi_agent_state import MultiAgentState

from app.workflows.schemas import (
    AgentResult,
    BookingRequirements,
    BookingAssistance
)

from app.tools.travel_tools import (
    search_hotels_tool,
    search_flights_tool,
    search_trains_tool
)

logger = logging.getLogger(__name__)

# ============================================================
# BOOKING SEARCH EXECUTION
# ============================================================

def execute_booking_search(
    requirements: BookingRequirements
) -> dict:

    """
    Execute the appropriate travel search tool.
    """

    try:

        booking_type = requirements.booking_type

        # HOTEL SEARCH

        if booking_type == "hotel":

            arguments = {
                "destination": requirements.destination,
                "check_in": str(requirements.check_in),
                "check_out": str(requirements.check_out),
                "guests": requirements.travelers,
                "rooms": requirements.rooms,
                "limit": 50
            }

            return search_hotels_tool.invoke(arguments)

        # FLIGHT SEARCH

        elif booking_type == "flight":

            travel_class = (
                requirements.travel_class
                .strip()
                .lower()
                .replace(" ", "_")
            )

            arguments = {
                "origin": requirements.origin,
                "destination": requirements.destination,
                "departure_date": str(
                    requirements.travel_date
                ),
                "passengers": requirements.travelers,
                "travel_class": travel_class,
                "limit": 50
            }

            return search_flights_tool.invoke(arguments)

        # TRAIN SEARCH

        elif booking_type == "train":

            travel_class = (
                requirements.travel_class
                .strip()
                .upper()
            )

            arguments = {
                "origin": requirements.origin,
                "destination": requirements.destination,
                "travel_date": str(
                    requirements.travel_date
                ),
                "passengers": requirements.travelers,
                "travel_class": travel_class,
                "limit": 50
            }

            return search_trains_tool.invoke(arguments)

        # UNSUPPORTED BOOKING TYPE

        return {
            "success": False,
            "error_code": "UNSUPPORTED_BOOKING_TYPE",
            "error": "This booking type is not supported.",
            "results": []
        }

    except (ValidationError, AttributeError, TypeError):

        return {
            "success": False,
            "error_code": "INVALID_REQUIREMENTS",
            "error": "Please check your booking requirements.",
            "results": []
        }

    except Exception:

        logger.exception("Booking search failed")

        return {
            "success": False,
            "error_code": "SEARCH_ERROR",
            "error": "Unable to complete the travel search.",
            "results": []
        }

# ============================================================
# BOOKING BUDGET FILTER
# ============================================================

def filter_booking_results(
    search_result: dict,
    budget: float | None = None
) -> dict:

    """
    Filter search results using the total booking budget.
    """

    if not search_result.get("success"):
        return search_result

    result = search_result.copy()

    options = result.get("results", [])

    result["original_total_results"] = len(options)

    if budget is not None:

        options = [
            option
            for option in options
            if option["total_price"] <= budget
        ]

    result["results"] = options

    result["total_results"] = len(options)

    result["budget"] = budget

    return result

# ============================================================
# FORMAT BOOKING SEARCH RESPONSE
# ============================================================

def format_booking_search_response(
    search_result: dict,
    booking_type: str
) -> str:

    """
    Convert structured search results into a readable response.
    """

    if not search_result.get("success"):

        return search_result.get(
            "error",
            "Travel search could not be completed."
        )

    options = search_result.get("results", [])

    if not options:

        return (
            "No matching travel options were found "
            "for your requirements and budget.\n\n"
            + search_result.get("disclaimer", "")
        )

    lines = [
        f"Found {len(options)} matching "
        f"{booking_type} options.",
        ""
    ]

    # Display demonstration warning

    if search_result.get("data_source") == "demo":

        lines.append(
            "Note: These are fictional demonstration options."
        )

        lines.append("")

    # Display cached result information

    if search_result.get("cached"):

        lines.append(
            "Results retrieved from cached search data."
        )

        lines.append("")

    # Display available options

    for index, option in enumerate(options, start=1):

        # HOTEL DETAILS

        if booking_type == "hotel":

            lines.extend([
                f"{index}. {option.get('name')}",
                f"Location: {option.get('destination')}",
                f"Rating: {option.get('rating')}",
                f"Room type: {option.get('room_type')}",
                f"Nights: {option.get('nights')}",
                f"Rooms: {option.get('rooms')}",
                (
                    "Price per room per night: INR "
                    f"{option.get('price_per_room_per_night', 0):,.2f}"
                ),
                (
                    "Total price: INR "
                    f"{option['total_price']:,.2f}"
                ),
                ""
            ])

        # FLIGHT DETAILS

        elif booking_type == "flight":

            lines.extend([
                (
                    f"{index}. {option.get('airline')} "
                    f"({option.get('flight_number')})"
                ),
                (
                    f"Route: {option.get('origin')} "
                    f"to {option.get('destination')}"
                ),
                f"Departure: {option.get('departure_time')}",
                f"Arrival: {option.get('arrival_time')}",
                f"Duration: {option.get('duration_minutes')} minutes",
                f"Stops: {option.get('stops')}",
                f"Class: {option.get('travel_class')}",
                (
                    "Price per person: INR "
                    f"{option.get('price_per_person', 0):,.2f}"
                ),
                (
                    "Total price: INR "
                    f"{option['total_price']:,.2f}"
                ),
                ""
            ])

        # TRAIN DETAILS

        elif booking_type == "train":

            lines.extend([
                (
                    f"{index}. {option.get('train_name')} "
                    f"({option.get('train_number')})"
                ),
                (
                    f"Route: {option.get('origin')} "
                    f"to {option.get('destination')}"
                ),
                f"Departure: {option.get('departure_time')}",
                f"Arrival: {option.get('arrival_time')}",
                f"Duration: {option.get('duration_minutes')} minutes",
                f"Class: {option.get('travel_class')}",
                (
                    "Price per person: INR "
                    f"{option.get('price_per_person', 0):,.2f}"
                ),
                (
                    "Total price: INR "
                    f"{option['total_price']:,.2f}"
                ),
                ""
            ])

    lines.append(
        search_result.get("disclaimer", "")
    )

    lines.append("")

    lines.append(
        "No reservation or payment has been completed."
    )

    lines.append(
        "You can select an option for further booking assistance."
    )

    return "\n".join(lines)

# ============================================================
# BOOKING AGENT
# ============================================================

def get_booking_management_guidance() -> str:

    return (
        "\n\nBooking Management:\n"
        "1. Select your preferred travel option.\n"
        "2. Review the travel details and estimated price.\n"
        "3. Explicitly confirm the simulated booking.\n"
        "4. Create the booking using the authenticated Booking API.\n"
        "5. View or cancel it from your booking history.\n\n"
        "No actual reservation or payment will be made."
    )


class BookingAgent(BaseAgent):

    """
    Specialized AI agent responsible for:

    1. Understanding booking requirements
    2. Identifying missing information
    3. Validating booking requirements
    4. Searching hotels, flights and trains
    5. Filtering results using budget
    6. Providing booking assistance
    """

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self):

        super().__init__(
            name="booking",
            tool_names=[]
        )

        # Search tools are executed directly after
        # requirements have been extracted and validated.

    # ========================================================
    # GET CURRENT DATE
    # ========================================================

    def get_current_date(self):

        return datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date()

    # ========================================================
    # BUILD CONTEXT
    # ========================================================

    def build_context(
        self,
        state: MultiAgentState
    ) -> str:

        requirements = state.get(
            "requirements", {}
        )

        if hasattr(requirements, "model_dump"):

            requirements = requirements.model_dump(
                mode="json"
            )

        history = []

        for message in state.get("messages", [])[-10:]:

            message_type = getattr(
                message, "type", ""
            )

            content = getattr(
                message, "content", ""
            )

            if (
                message_type in ["human", "ai"]
                and isinstance(content, str)
            ):

                history.append({
                    "role": message_type,
                    "content": content
                })

        context = {
            "current_date": str(
                self.get_current_date()
            ),
            "question": state.get("question", ""),
            "current_task": state.get("current_task", ""),
            "travel_requirements": requirements,
            "conversation_history": history
        }

        return json.dumps(
            context,
            indent=4,
            default=str
        )

    # ========================================================
    # EXTRACT BOOKING REQUIREMENTS
    # ========================================================

    def extract_booking_requirements(
        self,
        state: MultiAgentState
    ) -> BookingRequirements:

        model = get_langchain_model()

        structured_model = model.with_structured_output(
            BookingRequirements
        )

        system_prompt = """
You are the TravelMate AI Booking Agent.

Extract booking requirements from the user's request
and relevant conversation history.

Supported booking types:
- hotel
- flight
- train

Extract the following information:

- booking_type
- origin
- destination
- travel_date
- check_in
- check_out
- travelers
- rooms
- budget
- travel_class
- preferences

Rules:

1. Extract only information supplied by the user
   or clearly established in conversation history.

2. Do not invent dates, destinations, prices,
   budgets or traveler counts.

3. Use the current date to interpret relative dates.

4. Return dates in YYYY-MM-DD format.

5. Use null for missing information.

6. Hotel requirements include destination,
   check-in, check-out, travelers and rooms.

7. Flight requirements include origin, destination,
   travel date, travelers and travel class.

8. Train requirements include origin, destination,
   travel date, travelers and travel class.

9. Flight classes:
   economy, premium_economy, business, first.

10. Train classes:
    SL, 3A, 2A, 1A, CC, EC, 2S, 3E.

11. Budget must represent the total budget for
    the requested booking.

12. Do not treat the entire trip budget as
    the booking budget.

13. Do not treat a per-person or per-night
    price limit as a total booking budget.

14. Never claim that a booking or payment
    has been completed.

15. Never request passwords, OTPs,
    bank details or card information.

Return structured booking requirements.
"""

        messages = [
            SystemMessage(
                content=system_prompt
            ),
            HumanMessage(
                content=self.build_context(state)
            )
        ]

        result = structured_model.invoke(messages)

        if isinstance(result, BookingRequirements):

            return result

        return BookingRequirements.model_validate(
            result
        )

    # ========================================================
    # CHECK MISSING REQUIREMENTS
    # ========================================================

    def get_missing_fields(
        self,
        requirements: BookingRequirements
    ) -> list[str]:

        missing_fields = []

        if not requirements.booking_type:

            return ["booking_type"]

        booking_type = requirements.booking_type

        # HOTEL REQUIREMENTS

        if booking_type == "hotel":

            required_fields = [
                "destination",
                "check_in",
                "check_out",
                "travelers",
                "rooms",
                "budget"
            ]

        # FLIGHT AND TRAIN REQUIREMENTS

        elif booking_type in ["flight", "train"]:

            required_fields = [
                "origin",
                "destination",
                "travel_date",
                "travelers",
                "travel_class",
                "budget"
            ]

        # OTHER TRANSPORT TYPES

        else:

            required_fields = [
                "origin",
                "destination",
                "travel_date",
                "travelers",
                "budget"
            ]

        for field in required_fields:

            value = getattr(
                requirements,
                field,
                None
            )

            if value is None or value == "":

                missing_fields.append(field)

        return missing_fields

    # ========================================================
    # VALIDATE REQUIREMENTS
    # ========================================================

    def validate_requirements(
        self,
        requirements: BookingRequirements
    ) -> list[str]:

        errors = []

        today = self.get_current_date()

        booking_type = requirements.booking_type

        # Validate supported booking type

        if (
            booking_type is not None
            and booking_type not in [
                "hotel",
                "flight",
                "train"
            ]
        ):

            errors.append(
                "Currently only hotel, flight and train "
                "searches are supported."
            )

        # Validate travel date

        if requirements.travel_date:

            if requirements.travel_date < today:

                errors.append(
                    "Travel date cannot be in the past."
                )

        # Validate hotel dates

        if requirements.check_in:

            if requirements.check_in < today:

                errors.append(
                    "Check-in date cannot be in the past."
                )

        if (
            requirements.check_in
            and requirements.check_out
        ):

            if (
                requirements.check_out
                <= requirements.check_in
            ):

                errors.append(
                    "Check-out date must be after check-in date."
                )

        # Validate route

        if (
            booking_type in ["flight", "train"]
            and requirements.origin
            and requirements.destination
        ):

            if (
                requirements.origin.strip().casefold()
                == requirements.destination.strip().casefold()
            ):

                errors.append(
                    "Origin and destination cannot be the same."
                )

        # Validate traveler count

        traveler_limits = {
            "hotel": 20,
            "flight": 9,
            "train": 6
        }

        if requirements.travelers is not None:

            maximum = traveler_limits.get(
                booking_type, 20
            )

            if not 1 <= requirements.travelers <= maximum:

                errors.append(
                    f"Travelers must be between 1 and {maximum}."
                )

        # Validate hotel rooms

        if (
            booking_type == "hotel"
            and requirements.rooms is not None
        ):

            if not 1 <= requirements.rooms <= 10:

                errors.append(
                    "Hotel rooms must be between 1 and 10."
                )

        # Validate budget

        if requirements.budget is not None:

            if requirements.budget <= 0:

                errors.append(
                    "Booking budget must be greater than zero."
                )

        # Validate flight class

        if (
            booking_type == "flight"
            and requirements.travel_class
        ):

            travel_class = (
                requirements.travel_class
                .strip()
                .lower()
                .replace(" ", "_")
            )

            valid_classes = [
                "economy",
                "premium_economy",
                "business",
                "first"
            ]

            if travel_class not in valid_classes:

                errors.append(
                    "Invalid flight class. Choose economy, "
                    "premium_economy, business or first."
                )

        # Validate train class

        if (
            booking_type == "train"
            and requirements.travel_class
        ):

            travel_class = (
                requirements.travel_class
                .strip()
                .upper()
            )

            valid_classes = [
                "SL",
                "3A",
                "2A",
                "1A",
                "CC",
                "EC",
                "2S",
                "3E"
            ]

            if travel_class not in valid_classes:

                errors.append(
                    "Invalid train class. Choose SL, 3A, "
                    "2A, 1A, CC, EC, 2S or 3E."
                )

        return errors

    # ========================================================
    # GET NEXT STEPS
    # ========================================================

    def get_next_steps(
        self,
        requirements: BookingRequirements
    ) -> list[str]:

        booking_type = requirements.booking_type

        if booking_type == "hotel":

            return [
                "Review matching hotel options.",
                "Compare room prices and amenities.",
                "Verify actual room availability.",
                "Review cancellation policies.",
                "Select your preferred hotel."
            ]

        elif booking_type == "flight":

            return [
                "Review matching flight options.",
                "Compare fares and travel duration.",
                "Verify actual seat availability.",
                "Review baggage and cancellation policies.",
                "Select your preferred flight."
            ]

        elif booking_type == "train":

            return [
                "Review matching train options.",
                "Compare fares and travel classes.",
                "Verify actual railway seat availability.",
                "Review railway booking policies.",
                "Select your preferred train."
            ]

        return [
            "Select a supported booking type."
        ]

    # ========================================================
    # PREPARE BOOKING ASSISTANCE
    # ========================================================

    def prepare_booking_assistance(
        self,
        requirements: BookingRequirements
    ) -> BookingAssistance:

        missing_fields = self.get_missing_fields(
            requirements
        )

        validation_errors = self.validate_requirements(
            requirements
        )

        if missing_fields or validation_errors:

            status = "needs_input"

            next_steps = [
                "Provide missing or corrected booking information."
            ]

        else:

            status = "ready_for_search"

            next_steps = self.get_next_steps(
                requirements
            )

        return BookingAssistance(
            booking_type=requirements.booking_type,
            requirements=requirements,
            missing_fields=missing_fields,
            validation_errors=validation_errors,
            status=status,
            booking_mode="assistance_only",
            currency="INR",
            booking_confirmed=False,
            payment_completed=False,
            next_steps=next_steps,
            disclaimer=(
                "TravelMate provides booking assistance. "
                "Demo options are fictional. "
                "Actual availability and prices must be "
                "verified with authorized providers. "
                "No reservation or payment is completed."
            )
        )

    # ========================================================
    # BUILD BOOKING RESPONSE
    # ========================================================

    def build_booking_response(
        self,
        assistance: BookingAssistance
    ) -> str:

        if assistance.status == "needs_input":

            lines = [
                "I need some additional booking information."
            ]

            field_labels = {
                "booking_type": "Booking type: hotel, flight or train",
                "origin": "Departure city",
                "destination": "Destination",
                "travel_date": "Travel date",
                "check_in": "Hotel check-in date",
                "check_out": "Hotel check-out date",
                "travelers": "Number of travelers",
                "rooms": "Number of rooms",
                "budget": "Total booking budget in INR",
                "travel_class": "Preferred travel class"
            }

            if assistance.missing_fields:

                lines.append("")
                lines.append("Please provide:")

                for field in assistance.missing_fields:

                    label = field_labels.get(
                        field, field
                    )

                    lines.append(
                        f"- {label}"
                    )

            if assistance.validation_errors:

                lines.append("")
                lines.append("Please correct:")

                for error in assistance.validation_errors:

                    lines.append(
                        f"- {error}"
                    )

            return "\n".join(lines)

        return (
            "Your booking requirements are complete. "
            "TravelMate is ready to search for matching options."
        )

    # ========================================================
    # MAIN BOOKING AGENT EXECUTION
    # ========================================================

    def run(
        self,
        state: MultiAgentState
    ) -> AgentResult:

        try:

            logger.info(
                "Booking Agent execution started"
            )

            # STEP 1: EXTRACT REQUIREMENTS

            requirements = (
                self.extract_booking_requirements(state)
            )

            # STEP 2: PREPARE BOOKING ASSISTANCE

            assistance = self.prepare_booking_assistance(
                requirements
            )

            assistance_data = assistance.model_dump(
                mode="json"
            )

            # STEP 3: HANDLE MISSING INFORMATION

            if assistance.status == "needs_input":

                return AgentResult(
                    agent="booking",
                    success=False,
                    status="needs_input",
                    response=self.build_booking_response(
                        assistance
                    ),
                    data={
                        "booking": assistance_data,
                        "booking_type": requirements.booking_type,
                        "ready_for_search": False,
                        "search_executed": False,
                        "search_success": False,
                        "booking_confirmed": False,
                        "payment_completed": False,
                        "tool_results": []
                    },
                    tools_used=[],
                    sources=[],
                    error=None
                )

            # STEP 4: EXECUTE TRAVEL SEARCH

            search_result = execute_booking_search(
                requirements
            )

            # STEP 5: FILTER BY TOTAL BUDGET

            search_result = filter_booking_results(
                search_result,
                requirements.budget
            )

            # STEP 6: GENERATE RESPONSE

            response = format_booking_search_response(
                search_result,
                requirements.booking_type
            )

            # Only demo search options can be saved as simulated bookings.
            can_create_demo_booking = bool(
                search_result.get("success")
                and search_result.get("data_source") == "demo"
                and search_result.get("results")
            )

            if can_create_demo_booking:
                response += get_booking_management_guidance()

            # STEP 7: RECORD TOOL USAGE

            tool_names = {
                "hotel": "search_hotels_tool",
                "flight": "search_flights_tool",
                "train": "search_trains_tool"
            }

            selected_tool = tool_names.get(
                requirements.booking_type
            )

            tools_used = (
                [selected_tool]
                if selected_tool
                else []
            )

            search_success = search_result.get(
                "success",
                False
            )

            # STEP 8: PREPARE STRUCTURED RESULT

            result_data = {
                "booking": assistance_data,
                "booking_type": requirements.booking_type,
                "ready_for_search": True,
                "search_executed": True,
                "search_success": search_success,
                "search_result": search_result,
                "total_results": search_result.get(
                    "total_results", 0
                ),
                "booking_confirmed": False,
                "payment_completed": False,
                "tool_results": [
                    {
                        "tool": selected_tool,
                        "result": search_result
                    }
                ] if selected_tool else []
            }

            result_data["booking_management"] = {
                "enabled": True,
                "can_create_demo_booking": can_create_demo_booking,
                "mode": "simulation_only",
                "requires_user_confirmation": True,
                "requires_authentication": True,
                "create_booking_endpoint": "/bookings",
                "booking_history_endpoint": "/bookings",
                "booking_details_endpoint": "/bookings/{booking_id}",
                "cancel_booking_endpoint": "/bookings/{booking_id}/cancel",
                "booking_confirmed": False,
                "payment_completed": False
            }

            # STEP 9: HANDLE SEARCH FAILURE

            if not search_success:

                return AgentResult(
                    agent="booking",
                    success=False,
                    status="failed",
                    response=response,
                    data=result_data,
                    tools_used=tools_used,
                    sources=[],
                    error=search_result.get(
                        "error",
                        "Travel search failed."
                    )
                )

            # STEP 10: RETURN SUCCESSFUL RESULT

            logger.info(
                "Booking Agent completed successfully"
            )

            return AgentResult(
                agent="booking",
                success=True,
                status="completed",
                response=response,
                data=result_data,
                tools_used=tools_used,
                sources=[],
                error=None
            )

        except Exception:

            logger.exception(
                "Booking Agent execution failed"
            )

            return AgentResult(
                agent="booking",
                success=False,
                status="failed",
                response=(
                    "Unable to process your booking request. "
                    "Please try again."
                ),
                data={
                    "booking_confirmed": False,
                    "payment_completed": False,
                    "search_success": False
                },
                tools_used=[],
                sources=[],
                error="Booking Agent execution failed."
            )