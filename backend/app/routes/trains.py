
from fastapi import APIRouter, Depends, HTTPException, status

from app.models import User
from app.dependencies import get_current_user

from app.schemas import (
    TrainSearchRequest,
    TrainSearchResponse
)

from app.services.booking_service import (
    search_trains,
    TravelSearchError,
    TravelProviderUnavailableError
)

import logging

logger = logging.getLogger(__name__)

# Create train router

router = APIRouter(
    prefix="/trains",
    tags=["Trains"]
)

# ============================================================
# TRAIN SEARCH API
# ============================================================

@router.post(
    "/search",
    response_model=TrainSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search trains"
)
def search_train_endpoint(
    request: TrainSearchRequest,
    current_user: User = Depends(get_current_user)
):

    """
    Search trains based on origin, destination,
    travel date, passengers, class and budget.
    """

    try:

        response = search_trains(request)

        return response

    except TravelProviderUnavailableError:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Train search provider is unavailable."
        )

    except TravelSearchError:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to process train search."
        )

    except Exception:

        logger.exception(
            "Unexpected train search error"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected train search error occurred."
        )