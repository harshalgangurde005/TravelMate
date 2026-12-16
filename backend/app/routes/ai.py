import logging

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from app.models import User

from app.ai_schemas import (
    ChatRequest,
    RecommendationRequest,
    ResearchRequest,
    AIItineraryRequest,
    ComparisonRequest,
    BookingAssistanceRequest,
    AIResponse
)

from app.prompts.travel_prompts import (
    CHAT_PROMPT,
    DESTINATION_PROMPT,
    RESEARCH_PROMPT,
    ITINERARY_PROMPT,
    COMPARISON_PROMPT,
    BOOKING_PROMPT
)

from app.services.llm_service import (
    generate_response,
    LLMUnavailableError
)


# Configure logger
logger = logging.getLogger(__name__)


# Create AI router
router = APIRouter(
    prefix="/ai",
    tags=["AI Travel Assistant"]
)


# Common AI request handler
def process_ai_request(
    feature: str,
    prompt: str
) -> AIResponse:

    try:

        result = generate_response(prompt)

        return AIResponse(
            success=True,
            feature=feature,
            response=result
        )

    except LLMUnavailableError:

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable."
        )

    except Exception as error:

        logger.error(
            "AI request failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI response."
        )


# 1. General travel chatbot
@router.post(
    "/chat",
    response_model=AIResponse
)
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):

    prompt = CHAT_PROMPT.format(
        message=request.message
    )

    return process_ai_request(
        feature="chat",
        prompt=prompt
    )


# 2. Destination recommendations
@router.post(
    "/recommendations",
    response_model=AIResponse
)
def recommend_destinations(
    request: RecommendationRequest,
    current_user: User = Depends(get_current_user)
):

    prompt = DESTINATION_PROMPT.format(
        **request.model_dump()
    )

    return process_ai_request(
        feature="destination_recommendation",
        prompt=prompt
    )


# 3. Destination research
@router.post(
    "/research",
    response_model=AIResponse
)
def research_destination(
    request: ResearchRequest,
    current_user: User = Depends(get_current_user)
):

    prompt = RESEARCH_PROMPT.format(
        **request.model_dump()
    )

    return process_ai_request(
        feature="destination_research",
        prompt=prompt
    )


# 4. Personalized itinerary
@router.post(
    "/itinerary",
    response_model=AIResponse
)
def generate_itinerary(
    request: AIItineraryRequest,
    current_user: User = Depends(get_current_user)
):

    prompt = ITINERARY_PROMPT.format(
        **request.model_dump()
    )

    return process_ai_request(
        feature="itinerary_generation",
        prompt=prompt
    )


# 5. Destination comparison
@router.post(
    "/compare",
    response_model=AIResponse
)
def compare_destinations(
    request: ComparisonRequest,
    current_user: User = Depends(get_current_user)
):

    prompt = COMPARISON_PROMPT.format(
        **request.model_dump()
    )

    return process_ai_request(
        feature="destination_comparison",
        prompt=prompt
    )


# 6. Booking assistance
@router.post(
    "/booking-assistance",
    response_model=AIResponse
)
def booking_assistance(
    request: BookingAssistanceRequest,
    current_user: User = Depends(get_current_user)
):

    prompt = BOOKING_PROMPT.format(
        **request.model_dump(mode="json")
    )

    return process_ai_request(
        feature="booking_assistance",
        prompt=prompt
    )