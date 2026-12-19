from datetime import date, timedelta

import pytest

from pydantic import TypeAdapter, ValidationError

from app.main import app
from app.schemas import BookingCreate

from app.services.booking_service import (
    generate_booking_reference,
    get_selected_booking_option,
    BookingNotFoundError
)


booking_adapter = TypeAdapter(BookingCreate)


# ============================================================
# SAMPLE BOOKING REQUEST
# ============================================================

def sample_hotel_booking():

    check_in = date.today() + timedelta(days=10)
    check_out = check_in + timedelta(days=3)

    return {
        "booking_type": "hotel",
        "option_id": "DEMO-H002",
        "trip_id": None,
        "search_request": {
            "destination": "Manali",
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "guests": 2,
            "rooms": 1
        },
        "confirm_demo": True
    }


# ============================================================
# BOOKING REFERENCE TESTS
# ============================================================

def test_booking_reference():

    reference = generate_booking_reference()

    assert reference.startswith("TM-DEMO-")
    assert len(reference) <= 50


def test_unique_booking_references():

    references = {
        generate_booking_reference()
        for _ in range(100)
    }

    assert len(references) == 100


# ============================================================
# BOOKING VALIDATION TESTS
# ============================================================

def test_valid_hotel_booking():

    request = booking_adapter.validate_python(
        sample_hotel_booking()
    )

    assert request.booking_type == "hotel"
    assert request.option_id == "DEMO-H002"
    assert request.confirm_demo is True


def test_booking_requires_confirmation():

    data = sample_hotel_booking()
    data["confirm_demo"] = False

    with pytest.raises(ValidationError):
        booking_adapter.validate_python(data)


def test_booking_rejects_custom_price():

    data = sample_hotel_booking()
    data["total_amount"] = 1

    with pytest.raises(ValidationError):
        booking_adapter.validate_python(data)


def test_booking_rejects_custom_user_id():

    data = sample_hotel_booking()
    data["user_id"] = 999

    with pytest.raises(ValidationError):
        booking_adapter.validate_python(data)


def test_invalid_booking_type():

    data = sample_hotel_booking()
    data["booking_type"] = "invalid"

    with pytest.raises(ValidationError):
        booking_adapter.validate_python(data)


def test_invalid_trip_id():

    data = sample_hotel_booking()
    data["trip_id"] = -1

    with pytest.raises(ValidationError):
        booking_adapter.validate_python(data)


# ============================================================
# SERVER-SIDE OPTION VALIDATION
# ============================================================

def test_selected_hotel_option():

    request = booking_adapter.validate_python(
        sample_hotel_booking()
    )

    selected = get_selected_booking_option(request)

    assert selected["data_source"] == "demo"
    assert selected["option"]["hotel_id"] == "DEMO-H002"
    assert float(selected["option"]["total_price"]) == 3300.0


def test_invalid_option():

    data = sample_hotel_booking()
    data["option_id"] = "INVALID-HOTEL"

    request = booking_adapter.validate_python(data)

    with pytest.raises(BookingNotFoundError):
        get_selected_booking_option(request)


# ============================================================
# BOOKING API REGISTRATION
# ============================================================

def test_booking_endpoints():

    paths = app.openapi()["paths"]

    assert "/bookings" in paths
    assert "post" in paths["/bookings"]
    assert "get" in paths["/bookings"]
    assert "get" in paths["/bookings/{booking_id}"]
    assert "patch" in paths["/bookings/{booking_id}/cancel"]


# ============================================================
# API AUTHENTICATION CONFIGURATION
# ============================================================

def test_booking_api_security():

    paths = app.openapi()["paths"]

    endpoints = [
        ("/bookings", "post"),
        ("/bookings", "get"),
        ("/bookings/{booking_id}", "get"),
        ("/bookings/{booking_id}/cancel", "patch")
    ]

    for path, method in endpoints:

        security = paths[path][method].get("security")

        assert security, (
            f"Authentication missing: {method} {path}"
        )