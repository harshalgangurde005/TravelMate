
# ============================================================
# TRAVELMATE AI - BOOKING SERVICE
# ============================================================
# Features:
# 1. Hotel search
# 2. Destination filtering
# 3. Budget filtering
# 4. Rating filtering
# 5. Amenities filtering
# 6. Room availability checking
# 7. Guest capacity checking
# 8. Total price calculation
# 9. Sorting and result limits
# 10. Demo and live provider mode selection
# ============================================================


# ============================================================
# IMPORTS
# ============================================================

from decimal import Decimal, ROUND_HALF_UP

from app.config import settings

from app.schemas import (
    HotelSearchRequest,
    HotelSearchResult,
    HotelSearchResponse
)


# ============================================================
# CUSTOM EXCEPTIONS
# ============================================================


class TravelSearchError(Exception):
    """Base exception for travel search errors."""

    pass


class TravelProviderUnavailableError(TravelSearchError):
    """Raised when a travel API provider is unavailable."""

    pass


# ============================================================
# DEMO HOTEL DATABASE
# ============================================================
# All hotels, prices, ratings and room availability below
# are fictional and used only for development and testing.
# ============================================================


DEMO_HOTELS = [

    # --------------------------------------------------------
    # MANALI HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H001",
        "name": "Demo Himalayan Retreat",
        "destination": "Manali",
        "address": "Manali, Himachal Pradesh",
        "description": "Mountain-view accommodation.",
        "rating": 4.5,
        "price": 1800,
        "room_type": "Deluxe Room",
        "available_rooms": 5,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Parking",
            "Restaurant",
            "Mountain View"
        ]
    },

    {
        "hotel_id": "DEMO-H002",
        "name": "Demo Valley Stay",
        "destination": "Manali",
        "address": "Manali, Himachal Pradesh",
        "description": "Budget-friendly accommodation.",
        "rating": 3.8,
        "price": 1100,
        "room_type": "Standard Room",
        "available_rooms": 8,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Parking"
        ]
    },

    {
        "hotel_id": "DEMO-H003",
        "name": "Demo Snow Peak Resort",
        "destination": "Manali",
        "address": "Manali, Himachal Pradesh",
        "description": "Premium family accommodation.",
        "rating": 4.8,
        "price": 3500,
        "room_type": "Family Room",
        "available_rooms": 4,
        "max_guests_per_room": 4,
        "amenities": [
            "WiFi",
            "Parking",
            "Restaurant",
            "Spa",
            "Mountain View"
        ]
    },

    # --------------------------------------------------------
    # GOA HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H004",
        "name": "Demo Beachside Resort",
        "destination": "Goa",
        "address": "North Goa",
        "description": "Beachside holiday accommodation.",
        "rating": 4.6,
        "price": 2800,
        "room_type": "Deluxe Room",
        "available_rooms": 6,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Swimming Pool",
            "Restaurant",
            "Parking"
        ]
    },

    {
        "hotel_id": "DEMO-H005",
        "name": "Demo Coastal Inn",
        "destination": "Goa",
        "address": "South Goa",
        "description": "Affordable holiday accommodation.",
        "rating": 4.0,
        "price": 1400,
        "room_type": "Standard Room",
        "available_rooms": 10,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Parking",
            "AC"
        ]
    },

    # --------------------------------------------------------
    # JAIPUR HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H006",
        "name": "Demo Royal Heritage",
        "destination": "Jaipur",
        "address": "Jaipur, Rajasthan",
        "description": "Heritage-style accommodation.",
        "rating": 4.4,
        "price": 2200,
        "room_type": "Deluxe Room",
        "available_rooms": 7,
        "max_guests_per_room": 3,
        "amenities": [
            "WiFi",
            "Restaurant",
            "Parking",
            "AC"
        ]
    },

    # --------------------------------------------------------
    # SRINAGAR HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H007",
        "name": "Demo Kashmir Valley Stay",
        "destination": "Srinagar",
        "address": "Srinagar, Jammu and Kashmir",
        "description": "Scenic valley accommodation.",
        "rating": 4.5,
        "price": 2000,
        "room_type": "Deluxe Room",
        "available_rooms": 5,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Restaurant",
            "Mountain View"
        ]
    },

    # --------------------------------------------------------
    # MUNNAR HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H008",
        "name": "Demo Green Hills Resort",
        "destination": "Munnar",
        "address": "Munnar, Kerala",
        "description": "Nature-focused accommodation.",
        "rating": 4.6,
        "price": 2400,
        "room_type": "Family Room",
        "available_rooms": 4,
        "max_guests_per_room": 4,
        "amenities": [
            "WiFi",
            "Parking",
            "Restaurant",
            "Mountain View"
        ]
    },

    # --------------------------------------------------------
    # OOTY HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H009",
        "name": "Demo Hill View Inn",
        "destination": "Ooty",
        "address": "Ooty, Tamil Nadu",
        "description": "Affordable hill station accommodation.",
        "rating": 4.1,
        "price": 1600,
        "room_type": "Standard Room",
        "available_rooms": 6,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Parking"
        ]
    },

    # --------------------------------------------------------
    # MAHABALESHWAR HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H010",
        "name": "Demo Strawberry Retreat",
        "destination": "Mahabaleshwar",
        "address": "Mahabaleshwar, Maharashtra",
        "description": "Family holiday accommodation.",
        "rating": 4.3,
        "price": 1900,
        "room_type": "Deluxe Room",
        "available_rooms": 5,
        "max_guests_per_room": 3,
        "amenities": [
            "WiFi",
            "Parking",
            "Restaurant"
        ]
    },

    # --------------------------------------------------------
    # VARANASI HOTELS
    # --------------------------------------------------------

    {
        "hotel_id": "DEMO-H011",
        "name": "Demo Riverside Stay",
        "destination": "Varanasi",
        "address": "Varanasi, Uttar Pradesh",
        "description": "Riverside accommodation.",
        "rating": 4.2,
        "price": 1500,
        "room_type": "Standard Room",
        "available_rooms": 8,
        "max_guests_per_room": 2,
        "amenities": [
            "WiFi",
            "Restaurant",
            "AC"
        ]
    }
]


# ============================================================
# HOTEL PRICE CALCULATION
# ============================================================


def calculate_hotel_price(
    price_per_night: float,
    rooms: int,
    nights: int
) -> float:

    """
    Calculate the total accommodation cost.

    Formula:
        Total Price = Price Per Night * Rooms * Nights
    """

    # Validate number of rooms and nights

    if rooms <= 0 or nights <= 0:

        raise ValueError(
            "Rooms and nights must be positive"
        )

    # Convert price into Decimal for accurate calculation

    price = Decimal(str(price_per_night))

    # Validate room price

    if not price.is_finite() or price < 0:

        raise ValueError("Invalid room price")

    # Calculate total price

    total_price = price * rooms * nights

    # Round the result to two decimal places

    total_price = total_price.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return float(total_price)


# ============================================================
# DEMO HOTEL SEARCH SERVICE
# ============================================================


def search_demo_hotels(
    request: HotelSearchRequest
) -> HotelSearchResponse:

    """
    Search fictional demo hotels based on user requirements.

    Supports:
        - Destination
        - Room availability
        - Guest capacity
        - Maximum price
        - Minimum rating
        - Required amenities
        - Sorting
        - Result limit
    """

    # Store matching hotels

    results = []

    # Normalize destination for case-insensitive search

    destination = request.destination.casefold()

    # Calculate number of nights

    nights = (
        request.check_out - request.check_in
    ).days

    # Normalize requested amenities

    required_amenities = {
        amenity.strip().casefold()
        for amenity in request.amenities
        if amenity.strip()
    }

    # Search through all demo hotels

    for hotel in DEMO_HOTELS:

        # ----------------------------------------------------
        # STEP 1: DESTINATION FILTER
        # ----------------------------------------------------

        hotel_destination = hotel["destination"].casefold()

        if hotel_destination != destination:

            continue

        # ----------------------------------------------------
        # STEP 2: ROOM AVAILABILITY FILTER
        # ----------------------------------------------------

        available_rooms = hotel["available_rooms"]

        if available_rooms < request.rooms:

            continue

        # ----------------------------------------------------
        # STEP 3: GUEST CAPACITY FILTER
        # ----------------------------------------------------

        total_capacity = (
            hotel["max_guests_per_room"]
            * request.rooms
        )

        if request.guests > total_capacity:

            continue

        # ----------------------------------------------------
        # STEP 4: BUDGET FILTER
        # ----------------------------------------------------

        if request.max_price_per_night is not None:

            if hotel["price"] > request.max_price_per_night:

                continue

        # ----------------------------------------------------
        # STEP 5: RATING FILTER
        # ----------------------------------------------------

        if request.min_rating is not None:

            if hotel["rating"] < request.min_rating:

                continue

        # ----------------------------------------------------
        # STEP 6: AMENITIES FILTER
        # ----------------------------------------------------

        hotel_amenities = {
            amenity.casefold()
            for amenity in hotel["amenities"]
        }

        # Check whether all requested amenities are available

        if not required_amenities.issubset(
            hotel_amenities
        ):

            continue

        # ----------------------------------------------------
        # STEP 7: TOTAL PRICE CALCULATION
        # ----------------------------------------------------

        total_price = calculate_hotel_price(
            price_per_night=hotel["price"],
            rooms=request.rooms,
            nights=nights
        )

        # ----------------------------------------------------
        # STEP 8: CREATE HOTEL SEARCH RESULT
        # ----------------------------------------------------

        hotel_result = HotelSearchResult(

            hotel_id=hotel["hotel_id"],

            name=hotel["name"],

            destination=hotel["destination"],

            address=hotel["address"],

            description=hotel["description"],

            rating=hotel["rating"],

            price_per_room_per_night=hotel["price"],

            total_price=total_price,

            room_type=hotel["room_type"],

            rooms=request.rooms,

            nights=nights,

            amenities=hotel["amenities"],

            latitude=None,

            longitude=None,

            image_url=None,

            availability="available"
        )

        # Add matching hotel to the result list

        results.append(hotel_result)

    # --------------------------------------------------------
    # STEP 9: SORT HOTEL RESULTS
    # --------------------------------------------------------

    # Sort by lowest price

    if request.sort_by == "price_low":

        results.sort(
            key=lambda hotel: hotel.total_price
        )

    # Sort by highest price

    elif request.sort_by == "price_high":

        results.sort(
            key=lambda hotel: hotel.total_price,
            reverse=True
        )

    # Sort by highest rating

    elif request.sort_by == "rating":

        results.sort(
            key=lambda hotel: hotel.rating or 0,
            reverse=True
        )

    # --------------------------------------------------------
    # STEP 10: APPLY RESULT LIMIT
    # --------------------------------------------------------

    results = results[:request.limit]

    # --------------------------------------------------------
    # STEP 11: CREATE FINAL RESPONSE
    # --------------------------------------------------------

    response = HotelSearchResponse(

        success=True,

        provider="TravelMate Demo",

        data_source="demo",

        currency=settings.TRAVEL_SEARCH_CURRENCY,

        total_results=len(results),

        cached=False,

        destination=request.destination,

        check_in=request.check_in,

        check_out=request.check_out,

        results=results,

        disclaimer=(
            "Fictional demonstration hotels, prices, "
            "ratings and simulated room availability. "
            "Not real hotel offers or reservations. "
            "Additional taxes and fees are not included."
        )
    )

    return response


# ============================================================
# LIVE HOTEL SEARCH SERVICE
# ============================================================


def search_live_hotels(
    request: HotelSearchRequest
) -> HotelSearchResponse:

    """
    Search hotels using an authorized external API provider.

    Actual provider integration will be implemented later.
    """

    # Check whether provider credentials are configured

    if not settings.is_travel_provider_configured(
        "hotel"
    ):

        raise TravelProviderUnavailableError(
            "Live hotel provider is not configured."
        )

    # Prevent fictional data from being returned as live data

    raise TravelProviderUnavailableError(
        "Live hotel provider integration "
        "is not implemented yet."
    )


# ============================================================
# MAIN HOTEL SEARCH FUNCTION
# ============================================================


def search_hotels(
    request: HotelSearchRequest
) -> HotelSearchResponse:

    """
    Main entry point for hotel search.

    Selects the search provider based on the mode
    configured in the .env file.
    """

    # Get hotel search mode

    mode = settings.get_travel_search_mode(
        "hotel"
    )

    # Execute demo search

    if mode == "demo":

        return search_demo_hotels(request)

    # Execute live search

    if mode == "live":

        return search_live_hotels(request)

    # Handle unsupported search mode

    raise TravelSearchError(
        "Invalid hotel search mode."
    )


# ============================================================
# FLIGHT SEARCH SERVICE
# ============================================================
# Will be implemented in Phase 15 - Part 5.


# ============================================================
# TRAIN SEARCH SERVICE
# ============================================================
# Will be implemented in Phase 15 - Part 6.


# ============================================================
# REDIS SEARCH CACHING
# ============================================================
# Will be implemented in Phase 15 - Part 7.


# ============================================================
# BOOKING MANAGEMENT
# ============================================================
# Will be implemented in Phase 16.
