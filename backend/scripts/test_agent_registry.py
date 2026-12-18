
from unittest.mock import patch

from app.agents.base_agent import BaseAgent
from app.agents.supervisor_agent import SupervisorAgent

from app.agents.agent_registry import (
    get_available_agents,
    is_agent_available,
    get_agent,
    get_supervisor_agent,
    get_agent_info,
    get_all_agents_info,
    get_registry_info,
    execute_agent,
    clear_agent_registry_cache
)

from app.workflows.multi_agent_state import (
    create_multi_agent_state
)

from app.workflows.multi_agent_schemas import (
    AgentResult
)


def main():

    expected_agents = [
        "destination",
        "research",
        "itinerary",
        "comparison",
        "booking",
        "budget"
    ]

    # Test 1: Registered agents

    assert get_available_agents() == expected_agents

    print("Test 1: Registered agents passed.")


    # Test 2: Agent initialization

    for name in expected_agents:

        agent = get_agent(name)

        assert isinstance(agent, BaseAgent)
        assert agent.name == name

    print("Test 2: Agent initialization passed.")


    # Test 3: Supervisor Agent

    supervisor = get_supervisor_agent()

    assert isinstance(supervisor, SupervisorAgent)
    assert supervisor.name == "supervisor"

    print("Test 3: Supervisor Agent passed.")


    # Test 4: Agent availability

    assert is_agent_available("destination")
    assert is_agent_available("budget")
    assert not is_agent_available("unknown")
    assert not is_agent_available("")

    print("Test 4: Agent availability passed.")


    # Test 5: Name normalization

    assert get_agent("  RESEARCH  ").name == "research"

    print("Test 5: Name normalization passed.")


    # Test 6: Unknown agent

    try:

        get_agent("unknown")

    except ValueError:

        pass

    else:

        raise AssertionError("Unknown agent accepted.")

    print("Test 6: Unknown agent validation passed.")


    # Test 7: Agent caching

    first = get_agent("destination")
    second = get_agent("destination")

    assert first is second

    print("Test 7: Agent caching passed.")


    # Test 8: Supervisor caching

    assert get_supervisor_agent() is get_supervisor_agent()

    print("Test 8: Supervisor caching passed.")


    # Test 9: Agent information

    info = get_agent_info("budget")

    assert info["name"] == "budget"
    assert info["total_tools"] == 1
    assert "calculate_trip_budget" in info["tools"]

    print("Test 9: Agent information passed.")


    # Test 10: All agent information

    assert len(get_all_agents_info()) == 6

    print("Test 10: All agent information passed.")


    # Test 11: Registry information

    registry = get_registry_info()

    assert registry["total_agents"] == 7
    assert registry["total_specialized_agents"] == 6

    print("Test 11: Registry information passed.")


    # Test 12: Dynamic agent execution

    state = create_multi_agent_state(
        user_id=1,
        question="Find Manali"
    )

    agent = get_agent("destination")

    sample_result = AgentResult(
        agent="destination",
        success=True,
        status="completed",
        response="Sample destination response.",
        data={
            "destinations": [],
            "tool_results": []
        }
    )

    with patch.object(
        agent,
        "run",
        return_value=sample_result
    ) as mocked_run:

        result = execute_agent("destination", state)

        mocked_run.assert_called_once_with(state)

    assert result.success is True
    assert result.agent == "destination"

    print("Test 12: Dynamic execution passed.")


    # Test 13: Invalid result

    with patch.object(agent, "run", return_value={}):

        try:

            execute_agent("destination", state)

        except TypeError:

            pass

        else:

            raise AssertionError("Invalid result accepted.")

    print("Test 13: Invalid result validation passed.")


    # Test 14: Incorrect agent result name

    wrong_result = AgentResult(
        agent="research",
        success=True,
        status="completed",
        response="Incorrect agent result."
    )

    with patch.object(
        agent,
        "run",
        return_value=wrong_result
    ):

        try:

            execute_agent("destination", state)

        except ValueError:

            pass

        else:

            raise AssertionError("Incorrect agent name accepted.")

    print("Test 14: Agent identity validation passed.")


    # Test 15: Clear cache

    old_agent = get_agent("destination")
    old_supervisor = get_supervisor_agent()

    clear_agent_registry_cache()

    assert old_agent is not get_agent("destination")
    assert old_supervisor is not get_supervisor_agent()

    print("Test 15: Cache clearing passed.")


    print("\nAll Agent Registry tests passed.")


if __name__ == "__main__":

    main()
