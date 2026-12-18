
from app.agents.itinerary_agent import (
    ItineraryAgent
)

from app.workflows.multi_agent_state import (
    create_multi_agent_state
)

from app.workflows.multi_agent_schemas import (
    StructuredItinerary,
    ItineraryDay,
    ItineraryActivity
)


def main():

    agent = ItineraryAgent()

    state = create_multi_agent_state(

        user_id=1,

        question="Plan a two-day Manali trip",

        requirements={

            "destination": "Manali",

            "days": 2,

            "travelers": 2,

            "budget": 10000
        }
    )

    itinerary = StructuredItinerary(

        title="Manali Trip",

        destination="Manali",

        total_days=2,

        days=[

            ItineraryDay(

                day_number=1,

                title="Local Sightseeing",

                activities=[

                    ItineraryActivity(

                        period="morning",

                        title="Visit Hadimba Temple",

                        description="Temple sightseeing",

                        location="Manali",

                        place_id=1
                    )
                ],

                estimated_daily_cost=3000
            ),

            ItineraryDay(

                day_number=2,

                title="Explore Manali",

                activities=[

                    ItineraryActivity(

                        period="morning",

                        title="Visit Solang Valley",

                        description="Mountain sightseeing",

                        location="Manali",

                        place_id=99999
                    )
                ],

                estimated_daily_cost=4000
            )
        ]
    )

    validated = agent.validate_itinerary(

        itinerary,

        state,

        known_place_ids={1}
    )

    assert validated.total_days == 2

    assert len(validated.days) == 2

    assert validated.total_estimated_cost == 7000

    assert validated.travelers == 2

    assert validated.budget == 10000

    assert validated.days[0].activities[0].place_id == 1

    assert validated.days[1].activities[0].place_id is None

    print("Valid itinerary test passed.")

    print(
        "Total estimated cost:",
        validated.total_estimated_cost
    )

    print("Unknown attraction ID removed.")

    # Test incorrect duration

    invalid = validated.model_copy(
        deep=True
    )

    invalid.total_days = 3

    try:

        agent.validate_itinerary(
            invalid,
            state,
            {1}
        )

    except ValueError:

        print("Invalid duration correctly rejected.")

    else:

        raise AssertionError(
            "Invalid duration was accepted."
        )

    # Test incorrect day sequence

    invalid = validated.model_copy(
        deep=True
    )

    invalid.days[1].day_number = 1

    try:

        agent.validate_itinerary(
            invalid,
            state,
            {1}
        )

    except ValueError:

        print("Invalid day sequence correctly rejected.")

    else:

        raise AssertionError(
            "Invalid day sequence was accepted."
        )

    print("\nAll itinerary validation tests passed.")


if __name__ == "__main__":

    main()
