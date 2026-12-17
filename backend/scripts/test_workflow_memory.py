
from app.services.workflow_service import (
    run_travel_workflow
)

from app.services.workflow_memory_service import (
    load_workflow_memory,
    clear_workflow_memory
)

def main():

    user_id = 1

    session_id = None

    questions = [
        "I want to visit Manali.",
        "I am traveling from Nashik for 4 days.",
        "My total budget is 25000 INR for 2 people.",
        "I prefer traveling by train.",
        "Now create my complete travel itinerary."
    ]

    try:

        for index, question in enumerate(
            questions,
            start=1
        ):

            print("\n" + "=" * 60)

            print(f"MESSAGE {index}")

            print("User:", question)

            result = run_travel_workflow(
                user_id=user_id,
                question=question,
                session_id=session_id
            )

            session_id = result["session_id"]

            print("Success:", result["success"])

            print("Session ID:", session_id)

            print(
                "Memory loaded:",
                result["memory_loaded"]
            )

            print(
                "Memory saved:",
                result["memory_saved"]
            )

            print(
                "Requirements:",
                result["requirements"]
            )

            print(
                "Tools used:",
                result["tools_used"]
            )

            print(
                "AI:",
                result["response"]
            )

            if not result["success"]:

                print("Workflow failed.")

                break

            if not result["memory_saved"]:

                print("Memory could not be saved.")

                break

        if session_id:

            print("\nFINAL REDIS MEMORY:")

            memory = load_workflow_memory(
                user_id,
                session_id
            )

            print(memory)

    finally:

        if session_id:

            clear_workflow_memory(
                user_id,
                session_id
            )

            print("\nTest session cleaned up.")

if __name__ == "__main__":

    main()