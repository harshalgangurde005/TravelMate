
from unittest.mock import Mock

from app.services.langchain_service import (
    FallbackGeminiModel
)

def main():

    # Test 1: Primary model works

    primary = Mock()

    fallback = Mock()

    primary.invoke.return_value = (
        "Primary response"
    )

    model = FallbackGeminiModel(
        primary,
        fallback
    )

    assert model.invoke("Hello") == (
        "Primary response"
    )

    fallback.invoke.assert_not_called()

    print("Primary model test passed.")

    # Test 2: Primary model fails with 503

    primary = Mock()

    fallback = Mock()

    primary.invoke.side_effect = Exception(
        "503 UNAVAILABLE"
    )

    fallback.invoke.return_value = (
        "Fallback response"
    )

    model = FallbackGeminiModel(
        primary,
        fallback
    )

    assert model.invoke("Hello") == (
        "Fallback response"
    )

    print("Automatic fallback test passed.")

    # Test 3: Tool calling fallback

    primary = Mock()

    fallback = Mock()

    primary.bind_tools.return_value.invoke.side_effect = (
        Exception("503 UNAVAILABLE")
    )

    fallback.bind_tools.return_value.invoke.return_value = (
        "Fallback tool response"
    )

    model = FallbackGeminiModel(
        primary,
        fallback
    )

    tool_model = model.bind_tools([])

    assert tool_model.invoke("Hello") == (
        "Fallback tool response"
    )

    print("Tool calling fallback test passed.")

    # Test 4: Structured output fallback

    primary = Mock()

    fallback = Mock()

    primary.with_structured_output.return_value.invoke.side_effect = (
        Exception("503 UNAVAILABLE")
    )

    fallback.with_structured_output.return_value.invoke.return_value = {
        "destination": "Manali"
    }

    model = FallbackGeminiModel(
        primary,
        fallback
    )

    structured_model = (
        model.with_structured_output(dict)
    )

    assert structured_model.invoke("Hello") == {
        "destination": "Manali"
    }

    print("Structured output fallback test passed.")

    # Test 5: Authentication error

    primary = Mock()

    fallback = Mock()

    primary.invoke.side_effect = Exception(
        "401 UNAUTHORIZED"
    )

    model = FallbackGeminiModel(
        primary,
        fallback
    )

    try:

        model.invoke("Hello")

    except Exception as error:

        assert "401" in str(error)

    else:

        raise AssertionError(
            "Authentication error was not raised."
        )

    fallback.invoke.assert_not_called()

    print("Authentication error test passed.")

    # Test 6: Both models unavailable

    primary = Mock()

    fallback = Mock()

    primary.invoke.side_effect = Exception(
        "503 UNAVAILABLE"
    )

    fallback.invoke.side_effect = Exception(
        "503 UNAVAILABLE"
    )

    model = FallbackGeminiModel(
        primary,
        fallback
    )

    try:

        model.invoke("Hello")

    except Exception as error:

        assert "503" in str(error)

    else:

        raise AssertionError(
            "Model failure was not raised."
        )

    print("Both models unavailable test passed.")

    print("\nAll fallback tests passed.")

if __name__ == "__main__":

    main()