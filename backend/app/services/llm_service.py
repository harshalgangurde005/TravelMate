import logging
import time

from google import genai
from google.genai import types
from google.genai import errors

from app.config import settings
from app.prompts.travel_prompts import SYSTEM_PROMPT


# Configure logger
logger = logging.getLogger(__name__)


# Initialize Gemini client
client = genai.Client(
    api_key=settings.GEMINI_API_KEY,

    http_options=types.HttpOptions(
        timeout=30000,

        retry_options=types.HttpRetryOptions(
            attempts=1
        )
    )
)


# Temporary API errors
RETRYABLE_ERRORS = {
    429,
    500,
    502,
    503,
    504
}


# Custom exception
class LLMUnavailableError(RuntimeError):
    pass


# Generate response using a specific model
def generate_with_model(model: str, prompt: str) -> str:

    response = client.models.generate_content(

        model=model,

        contents=prompt,

        config=types.GenerateContentConfig(

            system_instruction=SYSTEM_PROMPT,

            temperature=0.7,

            max_output_tokens=4096
        )
    )

    if not response.text:
        raise RuntimeError("Empty response from Gemini")

    return response.text


# Main AI response function
def generate_response(prompt: str) -> str:

    # Validate user prompt
    if not prompt.strip():
        raise ValueError("Prompt cannot be empty")


    # Primary and fallback models
    models = list(dict.fromkeys([
        settings.GEMINI_MODEL,
        settings.GEMINI_FALLBACK_MODEL
    ]))

    last_error = None


    # Try each model
    for model in models:

        logger.info("Using Gemini model: %s", model)


        # Initial attempt + additional retries
        for attempt in range(settings.GEMINI_MAX_RETRIES + 1):

            try:

                result = generate_with_model(
                    model=model,
                    prompt=prompt
                )

                logger.info(
                    "AI response generated using %s",
                    model
                )

                return result


            except errors.APIError as error:

                last_error = error

                error_code = error.code

                logger.warning(
                    "Model: %s | Attempt: %s | Error: %s",
                    model,
                    attempt + 1,
                    error_code
                )


                # Model unavailable or not found
                if error_code == 404:
                    break


                # Do not retry permanent errors
                if error_code not in RETRYABLE_ERRORS:
                    raise


                # Check if another retry is allowed
                if attempt < settings.GEMINI_MAX_RETRIES:

                    delay = (
                        settings.GEMINI_RETRY_DELAY
                        * (2 ** attempt)
                    )

                    logger.warning(
                        "Retrying after %s seconds",
                        delay
                    )

                    time.sleep(delay)

                else:

                    logger.warning(
                        "Retries exhausted for %s",
                        model
                    )


        logger.warning(
            "Model %s failed. Trying next model.",
            model
        )


    # All models failed
    logger.error("All configured Gemini models failed")

    raise LLMUnavailableError(
        "AI service is temporarily unavailable. "
        "Please try again later."
    ) from last_error