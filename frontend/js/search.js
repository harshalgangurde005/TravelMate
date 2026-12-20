
// TravelMate AI - Travel Search Service

const SEARCH_TYPE = document.body.dataset.searchType;

let latestSearchRequest = null;

let searchBusy = false;

let bookingBusy = false;


// Search Configuration

const SEARCH_CONFIG = {

    hotel: {

        title: "Find your perfect stay",

        description:
            "Discover comfortable stays that match your budget.",

        endpoint: "/hotels/search",

        image:
            "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1920&q=85",

        icon: "hotel"

    },

    flight: {

        title: "Fly to your next destination",

        description:
            "Compare flight options and travel expenses.",

        endpoint: "/flights/search",

        image:
            "https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&fit=crop&w=1920&q=85",

        icon: "plane"

    },

    train: {

        title: "Explore India by train",

        description:
            "Find convenient and affordable railway journeys.",

        endpoint: "/trains/search",

        image:
            "https://images.unsplash.com/photo-1474487548417-781cb71495f3?auto=format&fit=crop&w=1920&q=85",

        icon: "train-front"

    }

};


// Initialize Search Page

document.addEventListener("DOMContentLoaded", async function () {

    const config = SEARCH_CONFIG[SEARCH_TYPE];

    if (!config) {
        return;
    }

    initializeSearchHero(config);

    initializeSearchFields();

    initializeSearchDates();

    initializeSearchTabs();

    initializeIcons();

    try {

        const user = await requireAuth();

        if (!user) {
            return;
        }

        document.getElementById("searchButton").disabled = false;

    } catch (error) {

        showSearchStatus(error.message);

        return;

    }

    document.getElementById("travelSearchForm")
        .addEventListener("submit", searchTravelOptions);

});


// Initialize Hero Section

function initializeSearchHero(config) {

    const hero = document.getElementById("searchHero");

    hero.style.backgroundImage = `
        linear-gradient(
            90deg,
            rgba(8, 34, 26, 0.88),
            rgba(8, 34, 26, 0.30)
        ),
        url("${config.image}")
    `;

    hero.innerHTML = `

        <div class="container">

            <span class="hero-label">

                <i data-lucide="${config.icon}"></i>

                TravelMate AI

            </span>

            <h1>${config.title}</h1>

            <p>${config.description}</p>

        </div>

    `;

    document.getElementById("searchTitle").textContent =
        "Search " + SEARCH_TYPE + "s";

}


// Highlight Active Tab

function initializeSearchTabs() {

    document.querySelectorAll("[data-tab]")
        .forEach(tab => {

            if (tab.dataset.tab === SEARCH_TYPE) {

                tab.classList.add("active");

            }

        });

}


// Create Input Field

function createInput(
    id,
    label,
    type = "text",
    attributes = ""
) {

    return `

        <div class="form-group">

            <label for="${id}">${label}</label>

            <input id="${id}"
                   type="${type}"
                   class="form-control"
                   ${attributes}>

        </div>

    `;

}


// Create Select Field

function createSelect(id, label, options) {

    return `

        <div class="form-group">

            <label for="${id}">${label}</label>

            <select id="${id}" class="form-control">

                ${options.map(option => `

                    <option value="${option[0]}">

                        ${option[1]}

                    </option>

                `).join("")}

            </select>

        </div>

    `;

}


// Initialize Search Fields

function initializeSearchFields() {

    const fields = document.getElementById("searchFields");

    if (SEARCH_TYPE === "hotel") {

        fields.innerHTML =

            createInput(
                "destination",
                "Destination",
                "text",
                'placeholder="Manali" minlength="2" maxlength="100" required'
            ) +

            createInput(
                "checkIn",
                "Check-in",
                "date",
                "required"
            ) +

            createInput(
                "checkOut",
                "Check-out",
                "date",
                "required"
            ) +

            createInput(
                "guests",
                "Guests",
                "number",
                'min="1" max="20" value="2" required'
            ) +

            createInput(
                "rooms",
                "Rooms",
                "number",
                'min="1" max="10" value="1" required'
            ) +

            createInput(
                "maxPrice",
                "Maximum price per night (₹)",
                "number",
                'min="1" placeholder="2000"'
            ) +

            createSelect(
                "minRating",
                "Minimum rating",
                [
                    ["", "Any rating"],
                    ["3", "3 stars and above"],
                    ["4", "4 stars and above"],
                    ["4.5", "4.5 stars and above"]
                ]
            ) +

            createSelect(
                "sortBy",
                "Sort by",
                [
                    ["price_low", "Lowest price"],
                    ["price_high", "Highest price"],
                    ["rating", "Highest rating"]
                ]
            );

    } else {

        const travelClasses = SEARCH_TYPE === "flight"

            ? [
                ["economy", "Economy"],
                ["premium_economy", "Premium Economy"],
                ["business", "Business"],
                ["first", "First Class"]
            ]

            : [
                ["SL", "Sleeper"],
                ["3A", "AC 3 Tier"],
                ["2A", "AC 2 Tier"],
                ["1A", "First AC"],
                ["CC", "AC Chair Car"],
                ["EC", "Executive Chair Car"],
                ["2S", "Second Sitting"],
                ["3E", "AC 3 Economy"]
            ];

        fields.innerHTML =

            createInput(
                "origin",
                "From",
                "text",
                'placeholder="Starting city" minlength="2" maxlength="100" required'
            ) +

            createInput(
                "destination",
                "To",
                "text",
                'placeholder="Destination city" minlength="2" maxlength="100" required'
            ) +

            createInput(
                "travelDate",
                "Travel date",
                "date",
                "required"
            ) +

            createInput(
                "passengers",
                "Passengers",
                "number",
                `min="1" max="${SEARCH_TYPE === "flight" ? 9 : 6}" value="2" required`
            ) +

            createSelect(
                "travelClass",
                "Travel class",
                travelClasses
            ) +

            createInput(
                "maxPrice",
                "Maximum price per person (₹)",
                "number",
                'min="1" placeholder="Optional"'
            ) +

            createSelect(
                "sortBy",
                "Sort by",
                [
                    ["price_low", "Lowest price"],
                    ["price_high", "Highest price"],
                    ["duration", "Shortest duration"]
                ]
            );

        if (SEARCH_TYPE === "flight") {

            fields.insertAdjacentHTML("beforeend", `

                <div class="form-group">

                    <label for="nonstopOnly">

                        <input type="checkbox"
                               id="nonstopOnly">

                        Nonstop flights only

                    </label>

                </div>

            `);

        }

    }

    const params = new URLSearchParams(window.location.search);

    document.getElementById("destination").value =
        params.get("destination") || "";

}


// Local Date Helper

function formatLocalDate(date) {

    return [

        date.getFullYear(),

        String(date.getMonth() + 1).padStart(2, "0"),

        String(date.getDate()).padStart(2, "0")

    ].join("-");

}


// Initialize Dates

function initializeSearchDates() {

    const today = formatLocalDate(new Date());

    document.querySelectorAll('input[type="date"]')
        .forEach(input => {

            input.min = today;

        });

    const checkIn = document.getElementById("checkIn");

    const checkOut = document.getElementById("checkOut");

    if (checkIn && checkOut) {

        checkIn.addEventListener("change", function () {

            if (!checkIn.value) {
                return;
            }

            const nextDay = new Date(
                checkIn.value + "T12:00:00"
            );

            nextDay.setDate(nextDay.getDate() + 1);

            checkOut.min = formatLocalDate(nextDay);

            if (checkOut.value < checkOut.min) {

                checkOut.value = checkOut.min;

            }

        });

    }

}


// Get Form Values

function fieldValue(id) {

    return document.getElementById(id).value.trim();

}


// Build API Request

function buildSearchRequest() {

    const maxPrice = fieldValue("maxPrice");

    if (SEARCH_TYPE === "hotel") {

        const request = {

            destination: fieldValue("destination"),

            check_in: fieldValue("checkIn"),

            check_out: fieldValue("checkOut"),

            guests: Number(fieldValue("guests")),

            rooms: Number(fieldValue("rooms")),

            sort_by: fieldValue("sortBy"),

            limit: 20

        };

        if (request.check_out <= request.check_in) {

            throw new Error(
                "Check-out must be after check-in."
            );

        }

        if (maxPrice) {

            request.max_price_per_night = Number(maxPrice);

        }

        const rating = fieldValue("minRating");

        if (rating) {

            request.min_rating = Number(rating);

        }

        return request;

    }

    const request = {

        origin: fieldValue("origin"),

        destination: fieldValue("destination"),

        passengers: Number(fieldValue("passengers")),

        travel_class: fieldValue("travelClass"),

        sort_by: fieldValue("sortBy"),

        limit: 20

    };

    if (
        request.origin.toLowerCase() ===
        request.destination.toLowerCase()
    ) {

        throw new Error(
            "Origin and destination must be different."
        );

    }

    if (maxPrice) {

        request.max_price_per_person = Number(maxPrice);

    }

    if (SEARCH_TYPE === "flight") {

        request.departure_date = fieldValue("travelDate");

        request.nonstop_only =
            document.getElementById("nonstopOnly").checked;

    } else {

        request.travel_date = fieldValue("travelDate");

    }

    return request;

}


// Show Search Status

function showSearchStatus(message) {

    const status = document.getElementById("searchStatus");

    status.hidden = false;

    status.textContent = message;

}


// Search Travel Options

async function searchTravelOptions(event) {

    event.preventDefault();

    if (searchBusy || bookingBusy) {
        return;
    }

    const button = document.getElementById("searchButton");

    const results = document.getElementById("searchResults");

    const count = document.getElementById("searchCount");

    let request;

    try {

        request = buildSearchRequest();

    } catch (error) {

        showSearchStatus(error.message);

        return;

    }

    searchBusy = true;

    button.disabled = true;

    button.textContent = "Searching...";

    results.replaceChildren();

    count.textContent = "";

    latestSearchRequest = null;

    showSearchStatus("Finding travel options...");

    try {

        const response = await API.post(

            SEARCH_CONFIG[SEARCH_TYPE].endpoint,

            request

        );

        if (response.success === false) {

            throw new Error(
                response.error || "Search failed."
            );

        }

        if (!Array.isArray(response.results)) {

            throw new Error(
                "Unexpected search response format."
            );

        }

        latestSearchRequest = request;

        renderSearchResults(response);

    } catch (error) {

        showSearchStatus(error.message);

    } finally {

        searchBusy = false;

        button.disabled = false;

        button.textContent = "Search";

    }

}


// Escape Dynamic HTML

function escapeSearchHTML(value) {

    return String(value ?? "")

        .replaceAll("&", "&amp;")

        .replaceAll("<", "&lt;")

        .replaceAll(">", "&gt;")

        .replaceAll('"', "&quot;")

        .replaceAll("'", "&#39;");

}


// Format Price

function travelPrice(value) {

    if (value === null || value === undefined) {

        return "Not available";

    }

    const amount = Number(value);

    if (!Number.isFinite(amount)) {

        return "Not available";

    }

    return new Intl.NumberFormat("en-IN", {

        style: "currency",

        currency: "INR",

        maximumFractionDigits: 2

    }).format(amount);

}


// Format Duration

function travelDuration(minutes) {

    if (minutes === null || minutes === undefined) {

        return "Not available";

    }

    const duration = Number(minutes);

    if (!Number.isFinite(duration)) {

        return "Not available";

    }

    return `${Math.floor(duration / 60)}h ${duration % 60}m`;

}


// Render Results

function renderSearchResults(response) {

    const container = document.getElementById("searchResults");

    const results = response.results;

    container.replaceChildren();

    document.getElementById("searchCount").textContent =
        `${results.length} options found`;

    if (results.length === 0) {

        showSearchStatus(
            "No matching options found. Try changing your filters."
        );

        return;

    }

    document.getElementById("searchStatus").hidden = true;

    results.forEach(option => {

        const card = document.createElement("article");

        card.className = "travel-result-card";

        if (SEARCH_TYPE === "hotel") {

            renderHotelCard(card, option);

        } else {

            renderTransportCard(card, option);

        }

        const button = card.querySelector(".book-option");

        button.addEventListener("click", function () {

            createDemoBooking(option, button);

        });

        container.appendChild(card);

    });

    initializeIcons();

}


// Render Hotel Result

function renderHotelCard(card, hotel) {

    const amenities = Array.isArray(hotel.amenities)
        ? hotel.amenities
        : [];

    card.innerHTML = `

        <div class="hotel-result-image">

            <img src="https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=700&q=80"
                 alt="Illustrative hotel photograph"
                 loading="lazy">

            <span>Illustrative photo</span>

        </div>

        <div class="travel-result-info">

            <span class="demo-label">DEMO HOTEL</span>

            <h3>${escapeSearchHTML(hotel.name)}</h3>

            <p>

                <i data-lucide="map-pin"></i>

                ${escapeSearchHTML(
                    hotel.address || hotel.destination
                )}

            </p>

            <p>${escapeSearchHTML(hotel.description)}</p>

            <p>

                Rating:
                ${escapeSearchHTML(hotel.rating ?? "Not available")}

                · ${escapeSearchHTML(hotel.room_type)}

            </p>

            <div class="amenity-list">

                ${amenities.map(amenity => `

                    <span>${escapeSearchHTML(amenity)}</span>

                `).join("")}

            </div>

        </div>

        <div class="travel-result-price">

            <strong>

                ${travelPrice(hotel.price_per_room_per_night)}

            </strong>

            <small>Per room / night</small>

            <p>

                Total: ${travelPrice(hotel.total_price)}

            </p>

            <small>

                ${escapeSearchHTML(hotel.rooms)} room(s),

                ${escapeSearchHTML(hotel.nights)} night(s)

            </small>

            <button class="btn btn-primary book-option"
                    ${hotel.availability !== "available" ? "disabled" : ""}>

                Demo Book

            </button>

        </div>

    `;

}


// Render Flight or Train Result

function renderTransportCard(card, option) {

    const isFlight = SEARCH_TYPE === "flight";

    const name = isFlight
        ? option.airline
        : option.train_name;

    const number = isFlight
        ? option.flight_number
        : option.train_number;

    const originStation = isFlight
        ? option.origin_airport
        : option.origin_station;

    const destinationStation = isFlight
        ? option.destination_airport
        : option.destination_station;

    card.classList.add("transport-result-card");

    card.innerHTML = `

        <div class="transport-result-icon">

            <i data-lucide="${isFlight ? "plane" : "train-front"}"></i>

        </div>

        <div class="travel-result-info">

            <span class="demo-label">

                DEMO ${isFlight ? "FLIGHT" : "TRAIN"}

            </span>

            <h3>${escapeSearchHTML(name)}</h3>

            <p>

                ${escapeSearchHTML(number)}

                · ${escapeSearchHTML(option.travel_class)}

            </p>

            <div class="transport-route">

                <div>

                    <strong>

                        ${escapeSearchHTML(option.departure_time)}

                    </strong>

                    <p>${escapeSearchHTML(option.origin)}</p>

                    <small>${escapeSearchHTML(originStation)}</small>

                </div>

                <div class="route-duration">

                    <small>

                        ${travelDuration(option.duration_minutes)}

                    </small>

                    <div class="route-line"></div>

                    <small>

                        ${isFlight
                            ? option.stops === 0
                                ? "Nonstop"
                                : escapeSearchHTML(option.stops) + " stop(s)"
                            : "Rail journey"}

                    </small>

                </div>

                <div>

                    <strong>

                        ${escapeSearchHTML(option.arrival_time)}

                    </strong>

                    <p>${escapeSearchHTML(option.destination)}</p>

                    <small>${escapeSearchHTML(destinationStation)}</small>

                </div>

            </div>

            <p>

                Availability:

                ${escapeSearchHTML(option.availability)}

            </p>

        </div>

        <div class="travel-result-price">

            <strong>

                ${travelPrice(option.price_per_person)}

            </strong>

            <small>Per person</small>

            <p>Total: ${travelPrice(option.total_price)}</p>

            <small>

                ${escapeSearchHTML(option.passengers)} passenger(s)

            </small>

            <button class="btn btn-primary book-option"
                    ${option.availability !== "available" ? "disabled" : ""}>

                Demo Book

            </button>

        </div>

    `;

}


// Create Simulated Booking

async function createDemoBooking(option, button) {

    if (bookingBusy || searchBusy || !latestSearchRequest) {

        return;

    }

    const optionId =

        SEARCH_TYPE === "hotel"

            ? option.hotel_id

            : SEARCH_TYPE === "flight"

                ? option.flight_id

                : option.train_id;

    if (!optionId) {

        alert("Booking option ID is missing.");

        return;

    }

    const confirmed = confirm(

        "Create a simulated booking?\n\n" +

        "Estimated total: " +

        travelPrice(option.total_price) +

        "\n\nNo real reservation or payment will be made."

    );

    if (!confirmed) {

        return;

    }

    bookingBusy = true;

    button.disabled = true;

    button.textContent = "Processing...";

    document.getElementById("searchButton").disabled = true;

    try {

        const response = await API.post("/bookings", {

            booking_type: SEARCH_TYPE,

            option_id: optionId,

            search_request: latestSearchRequest,

            confirm_demo: true

        });

        if (response.success === false) {

            throw new Error(
                response.error || "Demo booking failed."
            );

        }

        const booking = response.booking ?? response;

        if (!booking.booking_reference) {

            throw new Error(
                "Booking response could not be verified. Check your booking history before retrying."
            );

        }

        alert(

            "Demo booking created successfully!\n\n" +

            "Reference: " + booking.booking_reference +

            "\n\nNo payment was made."

        );

        window.location.href = "bookings.html";

    } catch (error) {

        alert(error.message);

        button.disabled = false;

        button.textContent = "Demo Book";

    } finally {

        bookingBusy = false;

        document.getElementById("searchButton").disabled = false;

    }

}
