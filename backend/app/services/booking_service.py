
# ============================================================
# TRAVELMATE AI - BOOKING SERVICE
# ============================================================
# Features:
# 1. Hotel Search Service
# 2. Flight Search Service
# 3. Price Calculation
# 4. Budget Filtering
# 5. Availability and Capacity Filtering
# 6. Sorting and Result Limits
# 7. Demo and Live Provider Configuration
# ============================================================

# ============================================================
# IMPORTS
# ============================================================

from decimal import Decimal, ROUND_HALF_UP
from datetime import date, datetime, time, timedelta, timezone

from app.config import settings

from app.schemas import (
    HotelSearchRequest,
    HotelSearchResult,
    HotelSearchResponse,
    FlightSearchRequest,
    FlightSearchResult,
    FlightSearchResponse,
    TrainSearchRequest,
    TrainSearchResult,
    TrainSearchResponse
)
# ============================================================
# CUSTOM EXCEPTIONS
# ============================================================

class TravelSearchError(Exception):
    """Base exception for travel search errors."""

    pass

class TravelProviderUnavailableError(TravelSearchError):
    """Raised when an external provider is unavailable."""

    pass

# ============================================================
# SECTION 1: DEMO HOTEL DATABASE
# ============================================================
# All hotel information is fictional demonstration data.
# ============================================================

DEMO_HOTELS = [

    # MANALI HOTELS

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

    # GOA HOTELS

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

    # JAIPUR HOTELS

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

    # SRINAGAR HOTELS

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

    # MUNNAR HOTELS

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

    # OOTY HOTELS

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

    # MAHABALESHWAR HOTELS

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

    # VARANASI HOTELS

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
# SECTION 2: HOTEL PRICE CALCULATION
# ============================================================

def calculate_hotel_price(
    price_per_night: float,
    rooms: int,
    nights: int
) -> float:

    """
    Calculate total accommodation cost.

    Formula:
        Total Price = Price Per Night * Rooms * Nights
    """

    # Validate rooms and nights

    if rooms <= 0 or nights <= 0:

        raise ValueError(
            "Rooms and nights must be positive"
        )

    # Convert price into Decimal

    price = Decimal(str(price_per_night))

    # Validate price

    if not price.is_finite() or price < 0:

        raise ValueError("Invalid room price")

    # Calculate total price

    total_price = price * rooms * nights

    # Round to two decimal places

    total_price = total_price.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return float(total_price)

# ============================================================
# SECTION 3: DEMO HOTEL SEARCH SERVICE
# ============================================================

def search_demo_hotels(
    request: HotelSearchRequest
) -> HotelSearchResponse:

    """
    Search fictional hotels according to user requirements.
    """

    results = []

    # Normalize destination

    destination = request.destination.strip().casefold()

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

    # Search through demo hotel database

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
        # STEP 8: CREATE HOTEL RESULT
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

        results.append(hotel_result)

    # --------------------------------------------------------
    # STEP 9: SORT HOTEL RESULTS
    # --------------------------------------------------------

    if request.sort_by == "price_low":

        results.sort(
            key=lambda hotel: hotel.total_price
        )

    elif request.sort_by == "price_high":

        results.sort(
            key=lambda hotel: hotel.total_price,
            reverse=True
        )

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
# SECTION 4: LIVE HOTEL SEARCH SERVICE
# ============================================================

def search_live_hotels(
    request: HotelSearchRequest
) -> HotelSearchResponse:

    """
    Search hotels using an authorized external provider.

    Actual live provider integration is pending.
    """

    if not settings.is_travel_provider_configured(
        "hotel"
    ):

        raise TravelProviderUnavailableError(
            "Live hotel provider is not configured."
        )

    raise TravelProviderUnavailableError(
        "Live hotel provider integration "
        "is not implemented yet."
    )

# ============================================================
# SECTION 5: MAIN HOTEL SEARCH FUNCTION
# ============================================================

def search_hotels(
    request: HotelSearchRequest
) -> HotelSearchResponse:

    """
    Select demo or live hotel search mode.
    """

    mode = settings.get_travel_search_mode("hotel")

    if mode == "demo":

        return search_demo_hotels(request)

    if mode == "live":

        return search_live_hotels(request)

    raise TravelSearchError(
        "Invalid hotel search mode."
    )

# ============================================================
# SECTION 6: DEMO FLIGHT DATABASE
# ============================================================
# All airlines, flight numbers, schedules, prices and
# seat inventories are fictional demonstration data.
# ============================================================

DEMO_FLIGHTS = [

    # MUMBAI TO DELHI

    {
        "flight_id": "DEMO-F001",
        "airline": "Demo Sky Airways",
        "flight_number": "DEMO-SA101",
        "origin": "Mumbai",
        "destination": "Delhi",
        "origin_airport": "BOM",
        "destination_airport": "DEL",
        "departure_time": "06:30",
        "duration_minutes": 135,
        "stops": 0,
        "available_seats": 20,
        "fares": {
            "economy": 4500,
            "premium_economy": 6500,
            "business": 12500
        },
        "baggage": "15 kg check-in baggage"
    },

    {
        "flight_id": "DEMO-F002",
        "airline": "Demo India Wings",
        "flight_number": "DEMO-IW202",
        "origin": "Mumbai",
        "destination": "Delhi",
        "origin_airport": "BOM",
        "destination_airport": "DEL",
        "departure_time": "10:15",
        "duration_minutes": 140,
        "stops": 0,
        "available_seats": 15,
        "fares": {
            "economy": 5200,
            "business": 14000,
            "first": 22000
        },
        "baggage": "20 kg check-in baggage"
    },

    {
        "flight_id": "DEMO-F003",
        "airline": "Demo Budget Air",
        "flight_number": "DEMO-BA303",
        "origin": "Mumbai",
        "destination": "Delhi",
        "origin_airport": "BOM",
        "destination_airport": "DEL",
        "departure_time": "14:00",
        "duration_minutes": 270,
        "stops": 1,
        "available_seats": 25,
        "fares": {
            "economy": 3800
        },
        "baggage": "15 kg check-in baggage"
    },

    # MUMBAI TO GOA

    {
        "flight_id": "DEMO-F004",
        "airline": "Demo Sky Airways",
        "flight_number": "DEMO-SA104",
        "origin": "Mumbai",
        "destination": "Goa",
        "origin_airport": "BOM",
        "destination_airport": "GOI",
        "departure_time": "08:00",
        "duration_minutes": 75,
        "stops": 0,
        "available_seats": 18,
        "fares": {
            "economy": 2800,
            "business": 8500
        },
        "baggage": "15 kg check-in baggage"
    },

    {
        "flight_id": "DEMO-F005",
        "airline": "Demo India Wings",
        "flight_number": "DEMO-IW205",
        "origin": "Mumbai",
        "destination": "Goa",
        "origin_airport": "BOM",
        "destination_airport": "GOX",
        "departure_time": "17:30",
        "duration_minutes": 80,
        "stops": 0,
        "available_seats": 12,
        "fares": {
            "economy": 3200,
            "business": 9000
        },
        "baggage": "20 kg check-in baggage"
    },

    # PUNE TO DELHI

    {
        "flight_id": "DEMO-F006",
        "airline": "Demo Sky Airways",
        "flight_number": "DEMO-SA106",
        "origin": "Pune",
        "destination": "Delhi",
        "origin_airport": "PNQ",
        "destination_airport": "DEL",
        "departure_time": "07:15",
        "duration_minutes": 130,
        "stops": 0,
        "available_seats": 20,
        "fares": {
            "economy": 4200,
            "business": 11000
        },
        "baggage": "15 kg check-in baggage"
    },

    # PUNE TO GOA

    {
        "flight_id": "DEMO-F007",
        "airline": "Demo Budget Air",
        "flight_number": "DEMO-BA307",
        "origin": "Pune",
        "destination": "Goa",
        "origin_airport": "PNQ",
        "destination_airport": "GOI",
        "departure_time": "12:30",
        "duration_minutes": 70,
        "stops": 0,
        "available_seats": 15,
        "fares": {
            "economy": 2600
        },
        "baggage": "15 kg check-in baggage"
    },

    # MUMBAI TO JAIPUR

    {
        "flight_id": "DEMO-F008",
        "airline": "Demo India Wings",
        "flight_number": "DEMO-IW208",
        "origin": "Mumbai",
        "destination": "Jaipur",
        "origin_airport": "BOM",
        "destination_airport": "JAI",
        "departure_time": "09:45",
        "duration_minutes": 115,
        "stops": 0,
        "available_seats": 22,
        "fares": {
            "economy": 3900,
            "business": 10500
        },
        "baggage": "20 kg check-in baggage"
    },

    # DELHI TO SRINAGAR

    {
        "flight_id": "DEMO-F009",
        "airline": "Demo Sky Airways",
        "flight_number": "DEMO-SA109",
        "origin": "Delhi",
        "destination": "Srinagar",
        "origin_airport": "DEL",
        "destination_airport": "SXR",
        "departure_time": "08:30",
        "duration_minutes": 90,
        "stops": 0,
        "available_seats": 16,
        "fares": {
            "economy": 4800,
            "business": 13000
        },
        "baggage": "15 kg check-in baggage"
    },

    # MUMBAI TO KOCHI

    {
        "flight_id": "DEMO-F010",
        "airline": "Demo India Wings",
        "flight_number": "DEMO-IW210",
        "origin": "Mumbai",
        "destination": "Kochi",
        "origin_airport": "BOM",
        "destination_airport": "COK",
        "departure_time": "11:00",
        "duration_minutes": 125,
        "stops": 0,
        "available_seats": 24,
        "fares": {
            "economy": 5100,
            "business": 13500
        },
        "baggage": "20 kg check-in baggage"
    },

    # MUMBAI TO VARANASI

    {
        "flight_id": "DEMO-F011",
        "airline": "Demo Sky Airways",
        "flight_number": "DEMO-SA111",
        "origin": "Mumbai",
        "destination": "Varanasi",
        "origin_airport": "BOM",
        "destination_airport": "VNS",
        "departure_time": "23:15",
        "duration_minutes": 145,
        "stops": 0,
        "available_seats": 10,
        "fares": {
            "economy": 4700,
            "business": 12000
        },
        "baggage": "15 kg check-in baggage"
    },

    # DELHI TO MUMBAI

    {
        "flight_id": "DEMO-F012",
        "airline": "Demo Budget Air",
        "flight_number": "DEMO-BA312",
        "origin": "Delhi",
        "destination": "Mumbai",
        "origin_airport": "DEL",
        "destination_airport": "BOM",
        "departure_time": "16:30",
        "duration_minutes": 140,
        "stops": 0,
        "available_seats": 20,
        "fares": {
            "economy": 4100
        },
        "baggage": "15 kg check-in baggage"
    }
]

# ============================================================
# SECTION 7: FLIGHT PRICE CALCULATION
# ============================================================

def calculate_flight_price(
    price_per_person: float,
    passengers: int
) -> float:

    """
    Calculate total flight ticket price.

    Formula:
        Total Price = Price Per Person * Passengers
    """

    # Validate number of passengers

    if passengers <= 0:

        raise ValueError(
            "Number of passengers must be positive."
        )

    # Convert price into Decimal

    price = Decimal(str(price_per_person))

    # Validate ticket price

    if not price.is_finite() or price < 0:

        raise ValueError(
            "Invalid flight ticket price."
        )

    # Calculate total price

    total_price = price * passengers

    # Round to two decimal places

    total_price = total_price.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return float(total_price)

# ============================================================
# SECTION 8: FLIGHT DATE AND TIME CALCULATION
# ============================================================

def calculate_flight_times(
    departure_date: date,
    departure_time: str,
    duration_minutes: int
) -> tuple[datetime, datetime]:

    """
    Calculate flight departure and arrival datetime.

    Supports next-day arrival automatically.
    """

    # Validate flight duration

    if duration_minutes <= 0:

        raise ValueError(
            "Flight duration must be positive."
        )

    # Indian Standard Time (UTC +05:30)

    india_timezone = timezone(
        timedelta(hours=5, minutes=30)
    )

    # Convert departure time string into time object

    flight_time = time.fromisoformat(
        departure_time
    )

    # Combine departure date and time

    departure = datetime.combine(
        departure_date,
        flight_time,
        tzinfo=india_timezone
    )

    # Calculate arrival datetime

    arrival = departure + timedelta(
        minutes=duration_minutes
    )

    return departure, arrival

# ============================================================
# SECTION 9: DEMO FLIGHT SEARCH SERVICE
# ============================================================

def search_demo_flights(
    request: FlightSearchRequest
) -> FlightSearchResponse:

    """
    Search fictional flights according to user requirements.

    Supports:
        - Origin and destination
        - Airport codes
        - Travel class
        - Passenger capacity
        - Budget filtering
        - Nonstop flights
        - Price and duration sorting
    """

    results = []

    # Normalize origin and destination

    origin = request.origin.strip().casefold()

    destination = request.destination.strip().casefold()

    # Search through demo flight database

    for flight in DEMO_FLIGHTS:

        # ----------------------------------------------------
        # STEP 1: ORIGIN FILTER
        # ----------------------------------------------------

        valid_origins = {
            flight["origin"].casefold(),
            flight["origin_airport"].casefold()
        }

        if origin not in valid_origins:

            continue

        # ----------------------------------------------------
        # STEP 2: DESTINATION FILTER
        # ----------------------------------------------------

        valid_destinations = {
            flight["destination"].casefold(),
            flight["destination_airport"].casefold()
        }

        if destination not in valid_destinations:

            continue

        # ----------------------------------------------------
        # STEP 3: TRAVEL CLASS FILTER
        # ----------------------------------------------------

        available_classes = flight["fares"]

        if request.travel_class not in available_classes:

            continue

        # Get ticket price for requested travel class

        price_per_person = available_classes[
            request.travel_class
        ]

        # ----------------------------------------------------
        # STEP 4: PASSENGER CAPACITY FILTER
        # ----------------------------------------------------

        if request.passengers > flight["available_seats"]:

            continue

        # ----------------------------------------------------
        # STEP 5: BUDGET FILTER
        # ----------------------------------------------------

        if request.max_price_per_person is not None:

            if price_per_person > request.max_price_per_person:

                continue

        # ----------------------------------------------------
        # STEP 6: NONSTOP FLIGHT FILTER
        # ----------------------------------------------------

        if request.nonstop_only:

            if flight["stops"] != 0:

                continue

        # ----------------------------------------------------
        # STEP 7: CALCULATE DEPARTURE AND ARRIVAL TIMES
        # ----------------------------------------------------

        departure, arrival = calculate_flight_times(

            departure_date=request.departure_date,

            departure_time=flight["departure_time"],

            duration_minutes=flight["duration_minutes"]
        )

        # Ignore flights whose departure time has passed

        if departure <= datetime.now(departure.tzinfo):

            continue

        # ----------------------------------------------------
        # STEP 8: CALCULATE TOTAL TICKET PRICE
        # ----------------------------------------------------

        total_price = calculate_flight_price(

            price_per_person=price_per_person,

            passengers=request.passengers
        )

        # ----------------------------------------------------
        # STEP 9: CREATE FLIGHT SEARCH RESULT
        # ----------------------------------------------------

        flight_result = FlightSearchResult(

            flight_id=flight["flight_id"],

            airline=flight["airline"],

            flight_number=flight["flight_number"],

            origin=flight["origin"],

            destination=flight["destination"],

            origin_airport=flight["origin_airport"],

            destination_airport=flight["destination_airport"],

            departure_time=departure,

            arrival_time=arrival,

            duration_minutes=flight["duration_minutes"],

            stops=flight["stops"],

            travel_class=request.travel_class,

            price_per_person=price_per_person,

            passengers=request.passengers,

            total_price=total_price,

            baggage=flight["baggage"],

            availability="unknown"
        )

        results.append(flight_result)

    # --------------------------------------------------------
    # STEP 10: SORT FLIGHT RESULTS
    # --------------------------------------------------------

    # Lowest price first

    if request.sort_by == "price_low":

        results.sort(
            key=lambda flight: flight.total_price
        )

    # Highest price first

    elif request.sort_by == "price_high":

        results.sort(
            key=lambda flight: flight.total_price,
            reverse=True
        )

    # Shortest duration first

    elif request.sort_by == "duration":

        results.sort(
            key=lambda flight: flight.duration_minutes
        )

    # --------------------------------------------------------
    # STEP 11: APPLY RESULT LIMIT
    # --------------------------------------------------------

    results = results[:request.limit]

    # --------------------------------------------------------
    # STEP 12: CREATE FINAL RESPONSE
    # --------------------------------------------------------

    response = FlightSearchResponse(

        success=True,

        provider="TravelMate Demo",

        data_source="demo",

        currency=settings.TRAVEL_SEARCH_CURRENCY,

        total_results=len(results),

        cached=False,

        origin=request.origin,

        destination=request.destination,

        departure_date=request.departure_date,

        results=results,

        disclaimer=(
            "Fictional demonstration flights, schedules, "
            "fares and simulated seat inventory. "
            "Not real flight offers or reservations. "
            "Actual seat availability is unknown. "
            "Additional taxes and fees are not included."
        )
    )

    return response

# ============================================================
# SECTION 10: LIVE FLIGHT SEARCH SERVICE
# ============================================================

def search_live_flights(
    request: FlightSearchRequest
) -> FlightSearchResponse:

    """
    Search flights using an authorized external API provider.

    Actual live provider integration is pending.
    """

    # Check provider configuration

    if not settings.is_travel_provider_configured(
        "flight"
    ):

        raise TravelProviderUnavailableError(
            "Live flight provider is not configured."
        )

    # Prevent fictional results from being returned as live data

    raise TravelProviderUnavailableError(
        "Live flight provider integration "
        "is not implemented yet."
    )

# ============================================================
# SECTION 11: MAIN FLIGHT SEARCH FUNCTION
# ============================================================

def search_flights(
    request: FlightSearchRequest
) -> FlightSearchResponse:

    """
    Main entry point for flight search.

    Selects demo or live search mode.
    """

    # Get flight search mode from configuration

    mode = settings.get_travel_search_mode(
        "flight"
    )

    # Execute demo flight search

    if mode == "demo":

        return search_demo_flights(request)

    # Execute live flight search

    if mode == "live":

        return search_live_flights(request)

    # Handle unsupported search mode

    raise TravelSearchError(
        "Invalid flight search mode."
    )

# ============================================================
# SECTION 12: TRAIN SEARCH SERVICE
#
# =================================================
# ============================================================
# DEMO TRAIN DATABASE
# ============================================================
# All train names, numbers, schedules, fares and seat
# inventories are fictional and used for development only.
# ============================================================


DEMO_TRAINS = [

    # NASHIK TO MUMBAI

    {
        "train_id": "DEMO-T001",
        "train_number": "DEMO-10001",
        "train_name": "Demo Nashik Mumbai Express",
        "origin": "Nashik",
        "destination": "Mumbai",
        "origin_station": "NK",
        "destination_station": "CSMT",
        "departure_time": "06:30",
        "duration_minutes": 210,
        "classes": {
            "SL": {
                "price": 180,
                "available_seats": 40
            },
            "3A": {
                "price": 550,
                "available_seats": 25
            },
            "2A": {
                "price": 850,
                "available_seats": 15
            }
        }
    },

    {
        "train_id": "DEMO-T002",
        "train_number": "DEMO-10002",
        "train_name": "Demo Godavari Express",
        "origin": "Nashik",
        "destination": "Mumbai",
        "origin_station": "NK",
        "destination_station": "LTT",
        "departure_time": "09:15",
        "duration_minutes": 240,
        "classes": {
            "2S": {
                "price": 120,
                "available_seats": 60
            },
            "CC": {
                "price": 450,
                "available_seats": 30
            },
            "3A": {
                "price": 600,
                "available_seats": 20
            }
        }
    },

    # MUMBAI TO DELHI

    {
        "train_id": "DEMO-T003",
        "train_number": "DEMO-10003",
        "train_name": "Demo Capital Superfast",
        "origin": "Mumbai",
        "destination": "Delhi",
        "origin_station": "MMCT",
        "destination_station": "NDLS",
        "departure_time": "16:30",
        "duration_minutes": 960,
        "classes": {
            "3A": {
                "price": 1800,
                "available_seats": 35
            },
            "2A": {
                "price": 2600,
                "available_seats": 20
            },
            "1A": {
                "price": 4200,
                "available_seats": 8
            }
        }
    },

    {
        "train_id": "DEMO-T004",
        "train_number": "DEMO-10004",
        "train_name": "Demo Mumbai Delhi Express",
        "origin": "Mumbai",
        "destination": "Delhi",
        "origin_station": "CSMT",
        "destination_station": "NDLS",
        "departure_time": "11:00",
        "duration_minutes": 1080,
        "classes": {
            "SL": {
                "price": 650,
                "available_seats": 50
            },
            "3A": {
                "price": 1500,
                "available_seats": 30
            },
            "2A": {
                "price": 2300,
                "available_seats": 15
            }
        }
    },

    # MUMBAI TO GOA

    {
        "train_id": "DEMO-T005",
        "train_number": "DEMO-10005",
        "train_name": "Demo Konkan Coastal Express",
        "origin": "Mumbai",
        "destination": "Goa",
        "origin_station": "CSMT",
        "destination_station": "MAO",
        "departure_time": "07:10",
        "duration_minutes": 540,
        "classes": {
            "SL": {
                "price": 350,
                "available_seats": 45
            },
            "3A": {
                "price": 950,
                "available_seats": 25
            },
            "2A": {
                "price": 1450,
                "available_seats": 15
            }
        }
    },

    {
        "train_id": "DEMO-T006",
        "train_number": "DEMO-10006",
        "train_name": "Demo Coastal Premium Express",
        "origin": "Mumbai",
        "destination": "Goa",
        "origin_station": "CSMT",
        "destination_station": "MAO",
        "departure_time": "05:30",
        "duration_minutes": 480,
        "classes": {
            "CC": {
                "price": 1400,
                "available_seats": 30
            },
            "EC": {
                "price": 2800,
                "available_seats": 10
            }
        }
    },

    # PUNE TO MUMBAI

    {
        "train_id": "DEMO-T007",
        "train_number": "DEMO-10007",
        "train_name": "Demo Deccan City Express",
        "origin": "Pune",
        "destination": "Mumbai",
        "origin_station": "PUNE",
        "destination_station": "CSMT",
        "departure_time": "07:00",
        "duration_minutes": 195,
        "classes": {
            "2S": {
                "price": 110,
                "available_seats": 70
            },
            "CC": {
                "price": 420,
                "available_seats": 35
            }
        }
    },

    # PUNE TO DELHI

    {
        "train_id": "DEMO-T008",
        "train_number": "DEMO-10008",
        "train_name": "Demo Pune Capital Express",
        "origin": "Pune",
        "destination": "Delhi",
        "origin_station": "PUNE",
        "destination_station": "NZM",
        "departure_time": "17:30",
        "duration_minutes": 1200,
        "classes": {
            "SL": {
                "price": 700,
                "available_seats": 40
            },
            "3A": {
                "price": 1700,
                "available_seats": 25
            },
            "2A": {
                "price": 2500,
                "available_seats": 15
            }
        }
    },

    # MUMBAI TO JAIPUR

    {
        "train_id": "DEMO-T009",
        "train_number": "DEMO-10009",
        "train_name": "Demo Rajasthan Heritage Express",
        "origin": "Mumbai",
        "destination": "Jaipur",
        "origin_station": "BDTS",
        "destination_station": "JP",
        "departure_time": "15:45",
        "duration_minutes": 1020,
        "classes": {
            "SL": {
                "price": 550,
                "available_seats": 45
            },
            "3A": {
                "price": 1350,
                "available_seats": 25
            },
            "2A": {
                "price": 2100,
                "available_seats": 15
            }
        }
    },

    # MUMBAI TO VARANASI

    {
        "train_id": "DEMO-T010",
        "train_number": "DEMO-10010",
        "train_name": "Demo Ganga Journey Express",
        "origin": "Mumbai",
        "destination": "Varanasi",
        "origin_station": "LTT",
        "destination_station": "BSB",
        "departure_time": "22:00",
        "duration_minutes": 1560,
        "classes": {
            "SL": {
                "price": 750,
                "available_seats": 45
            },
            "3A": {
                "price": 1850,
                "available_seats": 25
            },
            "3E": {
                "price": 1600,
                "available_seats": 30
            }
        }
    },

    # MUMBAI TO NASHIK

    {
        "train_id": "DEMO-T011",
        "train_number": "DEMO-10011",
        "train_name": "Demo Mumbai Nashik Express",
        "origin": "Mumbai",
        "destination": "Nashik",
        "origin_station": "CSMT",
        "destination_station": "NK",
        "departure_time": "18:00",
        "duration_minutes": 210,
        "classes": {
            "SL": {
                "price": 180,
                "available_seats": 40
            },
            "3A": {
                "price": 550,
                "available_seats": 25
            }
        }
    },

    # DELHI TO MUMBAI

    {
        "train_id": "DEMO-T012",
        "train_number": "DEMO-10012",
        "train_name": "Demo Western Capital Express",
        "origin": "Delhi",
        "destination": "Mumbai",
        "origin_station": "NDLS",
        "destination_station": "MMCT",
        "departure_time": "16:00",
        "duration_minutes": 990,
        "classes": {
            "SL": {
                "price": 700,
                "available_seats": 45
            },
            "3A": {
                "price": 1750,
                "available_seats": 30
            },
            "2A": {
                "price": 2550,
                "available_seats": 15
            },
            "1A": {
                "price": 4100,
                "available_seats": 8
            }
        }
    }
]


# ============================================================
# TRAIN PRICE CALCULATION
# ============================================================


def calculate_train_price(
    price_per_person: float,
    passengers: int
) -> float:

    """
    Calculate total train ticket fare.

    Formula:
        Total Price = Price Per Person * Passengers
    """

    # Validate passenger count

    if passengers <= 0:
        raise ValueError(
            "Number of passengers must be positive."
        )

    # Convert price into Decimal

    price = Decimal(str(price_per_person))

    # Validate ticket price

    if not price.is_finite() or price < 0:
        raise ValueError(
            "Invalid train ticket price."
        )

    # Calculate total ticket price

    total_price = price * passengers

    # Round to two decimal places

    total_price = total_price.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return float(total_price)


# ============================================================
# TRAIN DATE AND TIME CALCULATION
# ============================================================


def calculate_train_times(
    travel_date: date,
    departure_time: str,
    duration_minutes: int
) -> tuple[datetime, datetime]:

    """
    Calculate train departure and arrival datetime.

    Supports overnight and multi-day journeys.
    """

    if duration_minutes <= 0:
        raise ValueError(
            "Train duration must be positive."
        )

    # Indian Standard Time

    india_timezone = timezone(
        timedelta(hours=5, minutes=30)
    )

    # Convert departure time into time object

    train_time = time.fromisoformat(
        departure_time
    )

    # Combine travel date and departure time

    departure = datetime.combine(
        travel_date,
        train_time,
        tzinfo=india_timezone
    )

    # Calculate arrival datetime

    arrival = departure + timedelta(
        minutes=duration_minutes
    )

    return departure, arrival


# ============================================================
# DEMO TRAIN SEARCH SERVICE
# ============================================================


def search_demo_trains(
    request: TrainSearchRequest
) -> TrainSearchResponse:

    """
    Search fictional trains based on user requirements.

    Supports:
        - City names
        - Railway station codes
        - Travel class
        - Passenger capacity
        - Maximum ticket price
        - Price and duration sorting
        - Result limits
    """

    results = []

    # Normalize origin and destination

    origin = request.origin.strip().casefold()

    destination = request.destination.strip().casefold()

    # Search through all demo trains

    for train in DEMO_TRAINS:

        # ----------------------------------------------------
        # STEP 1: ORIGIN FILTER
        # ----------------------------------------------------

        valid_origins = {
            train["origin"].casefold(),
            train["origin_station"].casefold()
        }

        if origin not in valid_origins:
            continue

        # ----------------------------------------------------
        # STEP 2: DESTINATION FILTER
        # ----------------------------------------------------

        valid_destinations = {
            train["destination"].casefold(),
            train["destination_station"].casefold()
        }

        if destination not in valid_destinations:
            continue

        # ----------------------------------------------------
        # STEP 3: TRAVEL CLASS FILTER
        # ----------------------------------------------------

        available_classes = train["classes"]

        if request.travel_class not in available_classes:
            continue

        # Get requested class details

        class_details = available_classes[
            request.travel_class
        ]

        price_per_person = class_details["price"]

        simulated_seats = class_details[
            "available_seats"
        ]

        # ----------------------------------------------------
        # STEP 4: PASSENGER CAPACITY FILTER
        # ----------------------------------------------------

        if request.passengers > simulated_seats:
            continue

        # ----------------------------------------------------
        # STEP 5: BUDGET FILTER
        # ----------------------------------------------------

        if request.max_price_per_person is not None:

            if price_per_person > request.max_price_per_person:
                continue

        # ----------------------------------------------------
        # STEP 6: CALCULATE DEPARTURE AND ARRIVAL
        # ----------------------------------------------------

        departure, arrival = calculate_train_times(

            travel_date=request.travel_date,

            departure_time=train["departure_time"],

            duration_minutes=train["duration_minutes"]
        )

        # Ignore trains whose departure time has passed

        if departure <= datetime.now(departure.tzinfo):
            continue

        # ----------------------------------------------------
        # STEP 7: CALCULATE TOTAL TICKET PRICE
        # ----------------------------------------------------

        total_price = calculate_train_price(

            price_per_person=price_per_person,

            passengers=request.passengers
        )

        # ----------------------------------------------------
        # STEP 8: CREATE TRAIN SEARCH RESULT
        # ----------------------------------------------------

        train_result = TrainSearchResult(

            train_id=train["train_id"],

            train_number=train["train_number"],

            train_name=train["train_name"],

            origin=train["origin"],

            destination=train["destination"],

            origin_station=train["origin_station"],

            destination_station=train["destination_station"],

            departure_time=departure,

            arrival_time=arrival,

            duration_minutes=train["duration_minutes"],

            travel_class=request.travel_class,

            price_per_person=price_per_person,

            passengers=request.passengers,

            total_price=total_price,

            available_seats=None,

            availability="unknown"
        )

        results.append(train_result)

    # --------------------------------------------------------
    # STEP 9: SORT TRAIN RESULTS
    # --------------------------------------------------------

    # Lowest price first

    if request.sort_by == "price_low":

        results.sort(
            key=lambda train: train.total_price
        )

    # Highest price first

    elif request.sort_by == "price_high":

        results.sort(
            key=lambda train: train.total_price,
            reverse=True
        )

    # Shortest journey first

    elif request.sort_by == "duration":

        results.sort(
            key=lambda train: train.duration_minutes
        )

    # --------------------------------------------------------
    # STEP 10: APPLY RESULT LIMIT
    # --------------------------------------------------------

    results = results[:request.limit]

    # --------------------------------------------------------
    # STEP 11: CREATE FINAL RESPONSE
    # --------------------------------------------------------

    response = TrainSearchResponse(

        success=True,

        provider="TravelMate Demo",

        data_source="demo",

        currency=settings.TRAVEL_SEARCH_CURRENCY,

        total_results=len(results),

        cached=False,

        origin=request.origin,

        destination=request.destination,

        travel_date=request.travel_date,

        results=results,

        disclaimer=(
            "Fictional demonstration trains, schedules, "
            "fares and simulated seat inventory. "
            "Not real railway offers or reservations. "
            "Actual seat availability is unknown. "
            "Additional taxes and fees are not included."
        )
    )

    return response


# ============================================================
# LIVE TRAIN SEARCH SERVICE
# ============================================================


def search_live_trains(
    request: TrainSearchRequest
) -> TrainSearchResponse:

    """
    Search trains using an authorized railway API provider.

    Actual live provider integration is pending.
    """

    # Check provider configuration

    if not settings.is_travel_provider_configured(
        "train"
    ):

        raise TravelProviderUnavailableError(
            "Live train provider is not configured."
        )

    # Prevent demo data from being returned as live data

    raise TravelProviderUnavailableError(
        "Live train provider integration "
        "is not implemented yet."
    )


# ============================================================
# MAIN TRAIN SEARCH FUNCTION
# ============================================================


def search_trains(
    request: TrainSearchRequest
) -> TrainSearchResponse:

    """
    Main entry point for train search.

    Selects demo or live provider mode.
    """

    # Get configured search mode

    mode = settings.get_travel_search_mode(
        "train"
    )

    # Execute demo search

    if mode == "demo":

        return search_demo_trains(request)

    # Execute live search

    if mode == "live":

        return search_live_trains(request)

    # Handle unsupported search mode

    raise TravelSearchError(
        "Invalid train search mode."
    )
#============================================================
# Will be implemented in Phase 15 - Part 6.

# ============================================================
# SECTION 13: REDIS SEARCH CACHING
# ============================================================
# Will be implemented in Phase 15 - Part 7.

# ============================================================
# SECTION 14: BOOKING MANAGEMENT
# ============================================================
# Will be implemented in Phase 16.

# ============================================================
# END OF BOOKING SERVICE
# ============================================================