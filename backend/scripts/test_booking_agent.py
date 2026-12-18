
from datetime import timedelta

from app.agents.booking_agent import (
    BookingAgent
)

from app.workflows.multi_agent_schemas import (
    BookingRequirements
)

def main():

    agent = BookingAgent()

    today = agent.get_current_date()

    future_date = today + timedelta(days=30)

    # Test 1: Missing booking type

    requirements = BookingRequirements()

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "needs_input"

    assert "booking_type" in result.missing_fields

    print("Missing booking type test passed.")

    # Test 2: Incomplete hotel request

    requirements = BookingRequirements(

        booking_type="hotel",

        destination="Goa"
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "needs_input"

    assert "check_in" in result.missing_fields

    assert "rooms" in result.missing_fields

    print("Missing hotel details test passed.")

    # Test 3: Complete hotel request

    requirements = BookingRequirements(

        booking_type="hotel",

        destination="Goa",

        check_in=future_date,

        check_out=(
            future_date + timedelta(days=3)
        ),

        travelers=2,

        rooms=1,

        budget=10000
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "ready_for_search"

    assert result.missing_fields == []

    assert result.booking_confirmed is False

    assert result.payment_completed is False

    print("Complete hotel request test passed.")

    # Test 4: Invalid hotel dates

    requirements.check_out = (
        future_date - timedelta(days=1)
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "needs_input"

    assert len(result.validation_errors) > 0

    print("Invalid hotel dates test passed.")

    # Test 5: Complete flight request

    requirements = BookingRequirements(

        booking_type="flight",

        origin="Mumbai",

        destination="Goa",

        travel_date=future_date,

        travelers=2,

        travel_class="Economy",

        budget=15000
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "ready_for_search"

    print("Complete flight request test passed.")

    # Test 6: Same origin and destination

    requirements.destination = "Mumbai"

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "needs_input"

    assert len(result.validation_errors) > 0

    print("Invalid route test passed.")

    # Test 7: Past travel date

    requirements.destination = "Goa"

    requirements.travel_date = (
        today - timedelta(days=1)
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "needs_input"

    assert len(result.validation_errors) > 0

    print("Past travel date test passed.")

    # Test 8: Complete train request

    requirements = BookingRequirements(

        booking_type="train",

        origin="Nashik",

        destination="Mumbai",

        travel_date=future_date,

        travelers=2,

        travel_class="3AC",

        budget=3000
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "ready_for_search"

    print("Complete train request test passed.")

    # Test 9: Complete bus request

    requirements = BookingRequirements(

        booking_type="bus",

        origin="Nashik",

        destination="Pune",

        travel_date=future_date,

        travelers=2,

        budget=2000
    )

    result = agent.prepare_booking_assistance(
        requirements
    )

    assert result.status == "ready_for_search"

    print("Complete bus request test passed.")

    # Test 10: Booking safety

    assert result.booking_confirmed is False

    assert result.payment_completed is False

    assert result.booking_mode == "assistance_only"

    response = agent.build_booking_response(
        result
    )

    assert (
        "No actual reservation or payment"
        in response
    )

    print("Booking safety test passed.")

    print("\nAll booking validation tests passed.")

if __name__ == "__main__":

    main()