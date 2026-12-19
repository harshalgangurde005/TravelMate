
from fastapi import APIRouter, Depends, HTTPException, status

from app.models import User
from app.dependencies import get_current_user

from app.schemas import (
    HotelSearchRequest,
    HotelSearchResponse
)

from app.services.booking_service import (
    search_hotels,
    TravelSearchError,
    TravelProviderUnavailableError
)

import logging

logger = logging.getLogger(__name__)

# Create hotel router

router = APIRouter(
    prefix="/hotels",
    tags=["Hotels"]
)

# ============================================================
# HOTEL SEARCH API
# ============================================================

@router.post(
    "/search",
    response_model=HotelSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search hotels"
)
def search_hotel_endpoint(
    request: HotelSearchRequest,
    current_user: User = Depends(get_current_user)
):

    """
    Search hotels based on destination, dates,
    guests, rooms, budget and amenities.
    """

    try:

        response = search_hotels(request)

        return response

    except TravelProviderUnavailableError:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Hotel search provider is unavailable."
        )

    except TravelSearchError:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to process hotel search."
        )

    except Exception:

        logger.exception(
            "Unexpected hotel search error"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected hotel search error occurred."
        )