
from unittest.mock import patch

from app.agents.budget_agent import (
    BudgetAgent
)

from app.workflows.multi_agent_state import (
    create_multi_agent_state
)

from app.workflows.multi_agent_schemas import (
    BudgetRequirements
)


def create_sample_requirements():

    return BudgetRequirements(

        destination="Manali",

        days=4,

        travelers=2,

        rooms=1,

        budget=25000,

        hotel_per_night=1500,

        food_per_person_per_day=500,

        transport_per_person=3000,

        activities_per_person=1000,

        miscellaneous=1000
    )


def main():

    agent = BudgetAgent()


    # Test 1: Missing requirements

    requirements = BudgetRequirements()

    missing = agent.get_missing_fields(
        requirements
    )

    assert "days" in missing

    assert "travelers" in missing

    print("Missing requirements test passed.")


    # Test 2: Complete budget requirements

    requirements = create_sample_requirements()

    assert agent.get_missing_fields(
        requirements
    ) == []

    print("Complete requirements test passed.")


    # Test 3: Expense calculation

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.nights == 3

    assert result.accommodation_cost == 4500

    assert result.food_cost == 4000

    assert result.transportation_cost == 6000

    assert result.activities_cost == 2000

    assert result.miscellaneous_cost == 1000

    assert result.total_cost == 17500

    print("Expense calculation test passed.")


    # Test 4: Per-person calculation

    assert result.cost_per_person == 8750

    print("Per-person calculation test passed.")


    # Test 5: Within budget

    assert result.within_budget is True

    assert result.remaining_budget == 7500

    assert result.budget_shortfall == 0

    print("Within budget test passed.")


    # Test 6: Over budget

    requirements = create_sample_requirements()

    requirements.budget = 15000

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.within_budget is False

    assert result.budget_shortfall == 2500

    assert result.remaining_budget == 0

    print("Over budget test passed.")


    # Test 7: Exact budget

    requirements.budget = 17500

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.within_budget is True

    assert result.remaining_budget == 0

    print("Exact budget test passed.")


    # Test 8: Unknown budget

    requirements.budget = None

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.within_budget is None

    assert result.remaining_budget is None

    assert result.budget_shortfall is None

    print("Unknown budget test passed.")


    # Test 9: Zero budget

    requirements.budget = 0

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.within_budget is False

    assert result.budget_shortfall == 17500

    print("Zero budget test passed.")


    # Test 10: One-day trip

    requirements = create_sample_requirements()

    requirements.days = 1

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.nights == 0

    assert result.accommodation_cost == 0

    print("One-day trip test passed.")


    # Test 11: Multiple rooms

    requirements = create_sample_requirements()

    requirements.rooms = 2

    result = agent.calculate_breakdown(
        requirements
    )

    assert result.accommodation_cost == 9000

    assert result.total_cost == 22000

    print("Multiple rooms test passed.")


    # Test 12: Complete agent execution
    # Mock AI extraction to avoid API usage.

    requirements = create_sample_requirements()

    state = create_multi_agent_state(
        1,
        "Calculate my trip budget"
    )

    with patch.object(
        agent,
        "extract_budget_requirements",
        return_value=requirements
    ):

        result = agent.run(state)

    assert result.success, result.error

    assert result.status == "completed"

    assert result.data["total_cost"] == 17500

    assert (
        "calculate_trip_budget"
        in result.tools_used
    )

    print("Complete agent execution test passed.")


    # Test 13: Clarification response

    with patch.object(
        agent,
        "extract_budget_requirements",
        return_value=BudgetRequirements()
    ):

        result = agent.run(state)

    assert result.status == "needs_input"

    assert result.success is False

    assert result.tools_used == []

    print("Clarification test passed.")


    print("\nAll budget agent tests passed.")


if __name__ == "__main__":

    main()
