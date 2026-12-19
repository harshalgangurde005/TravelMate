
from fastapi import APIRouter, Depends, HTTPException, status

from app.models import User
from app.dependencies import get_current_user

from app.schemas import (
    FlightSearchRequest,
    FlightSearchResponse
)

from app.services.booking_service import (
    search_flights,
    TravelSearchError,
    TravelProviderUnavailableError
)

import logging

logger = logging.getLogger(__name__)

# Create flight router

router = APIRouter(
    prefix="/flights",
    tags=["Flights"]
)

# ============================================================
# FLIGHT SEARCH API
# ============================================================

@router.post(
    "/search",
    response_model=FlightSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search flights"
)
def search_flight_endpoint(
    request: FlightSearchRequest,
    current_user: User = Depends(get_current_user)
):

    """
    Search flights based on origin, destination,
    departure date, passengers, class and budget.
    """

    try:

        response = search_flights(request)

        return response

    except TravelProviderUnavailableError:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Flight search provider is unavailable."
        )

    except TravelSearchError:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to process flight search."
        )

    except Exception:

        logger.exception(
            "Unexpected flight search error"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected flight search error occurred."
        )