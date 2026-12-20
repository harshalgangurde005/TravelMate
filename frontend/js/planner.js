
// TravelMate AI - Trip Planner

document.addEventListener("DOMContentLoaded", async function () {

    const form = document.getElementById("plannerForm");

    const status = document.getElementById("plannerStatus");

    try {

        const user = await requireAuth();

        if (!user) {
            return;
        }

    } catch (error) {

        status.textContent = error.message;

        document.getElementById("generateButton").disabled = true;

        return;

    }

    initializePlannerDates();

    const params = new URLSearchParams(window.location.search);

    document.getElementById("destination").value =
        params.get("destination") || "";

    form.addEventListener("submit", generateTravelPlan);

});


// Initialize Date Fields

function initializePlannerDates() {

    const now = new Date();

    const today = [
        now.getFullYear(),
        String(now.getMonth() + 1).padStart(2, "0"),
        String(now.getDate()).padStart(2, "0")
    ].join("-");

    const startDate = document.getElementById("startDate");

    const endDate = document.getElementById("endDate");

    startDate.min = today;

    endDate.min = today;

    startDate.addEventListener("change", function () {

        endDate.min = startDate.value;

        if (endDate.value < startDate.value) {
            endDate.value = startDate.value;
        }

    });

}


// Generate Travel Plan

async function generateTravelPlan(event) {

    event.preventDefault();

    const button = document.getElementById("generateButton");

    const status = document.getElementById("plannerStatus");

    const result = document.getElementById("plannerResponse");

    const actions = document.getElementById("plannerActions");

    const agents = document.getElementById("plannerAgents");

    const origin = document.getElementById("origin").value.trim();

    const destination =
        document.getElementById("destination").value.trim();

    const startDate = document.getElementById("startDate").value;

    const endDate = document.getElementById("endDate").value;

    const travelers = document.getElementById("travelers").value;

    const budget = document.getElementById("budget").value;

    const travelMode = document.getElementById("travelMode").value;

    const preferences =
        document.getElementById("preferences").value.trim();

    const interests = Array.from(

        document.querySelectorAll(
            'input[name="interests"]:checked'
        )

    ).map(input => input.value);


    // Validate Travel Dates

    if (endDate < startDate) {

        status.textContent =
            "End date cannot be before the start date.";

        return;

    }

    const days = Math.round(

        (Date.parse(endDate) - Date.parse(startDate))
        / 86400000

    ) + 1;


    // Build AI Request

    const question = `
        Create a personalized travel plan.

        Starting city: ${origin}
        Destination: ${destination || "Recommend suitable destinations"}
        Start date: ${startDate}
        End date: ${endDate}
        Duration: ${days} days
        Travelers: ${travelers}
        Total group budget: INR ${budget}
        Preferred transport: ${travelMode}
        Interests: ${interests.join(", ") || "Any"}
        Additional preferences: ${preferences || "None"}

        Provide suitable destinations if needed,
        a day-by-day itinerary, visiting places,
        transportation options and estimated expenses.
        Clearly identify estimates and demo booking data.
    `.trim();


    // Loading State

    button.disabled = true;

    button.textContent = "Generating travel plan...";

    status.textContent =
        "AI agents are processing your travel preferences. Please wait.";

    result.textContent = "";

    agents.replaceChildren();

    actions.hidden = true;

    try {

        const response = await API.post("/chat", {

            question: question

        });

        if (response.success === false) {

            throw new Error(
                response.error || "Unable to generate travel plan."
            );

        }

        result.textContent =
            response.response || "No travel plan was returned.";

        status.textContent =
            response.status === "needs_input"
                ? "Additional information is required."
                : "AI response generated.";

        displayCompletedAgents(response.completed_agents || []);

        if (response.session_id) {

            document.getElementById("continueChat").href =
                "chatbot.html?session_id=" +
                encodeURIComponent(response.session_id);

            actions.hidden = false;

        }

    } catch (error) {

        status.textContent = error.message;

    } finally {

        button.disabled = false;

        button.textContent = "Generate AI Travel Plan";

    }

}


// Display Completed AI Agents

function displayCompletedAgents(agents) {

    const container = document.getElementById("plannerAgents");

    container.replaceChildren();

    agents.forEach(agent => {

        const item = document.createElement("span");

        item.className = "agent-chip";

        item.textContent = String(agent)
            .replaceAll("_", " ") + " completed";

        container.appendChild(item);

    });

}
