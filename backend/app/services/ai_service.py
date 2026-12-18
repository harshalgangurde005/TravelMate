
# ============================================================
# app/services/llm_service.py
# ============================================================

import logging
import time

from google import genai
from google.genai import types
from google.genai import errors

from app.config import settings
from app.prompts.agent_prompts import SYSTEM_PROMPT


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


# ============================================================
# app/services/langchain_service.py
# ============================================================

import logging
import re

from functools import lru_cache

from langchain_google_genai import (
    ChatGoogleGenerativeAI
)

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.config import settings

from app.prompts.agent_prompts import (
    SYSTEM_PROMPT
)


# Check whether an API error is temporary

def is_retryable_error(error: Exception) -> bool:

    retryable_codes = {
        429, 500, 502, 503, 504
    }

    current = error

    visited = set()

    while current is not None:

        if id(current) in visited:

            break

        visited.add(id(current))

        for attribute in [
            "status_code",
            "code"
        ]:

            code = getattr(
                current,
                attribute,
                None
            )

            try:

                if int(code) in retryable_codes:

                    return True

            except (TypeError, ValueError):

                pass

        message = str(current).upper()

        if re.search(
            r"\b(429|500|502|503|504)\b",
            message
        ):

            return True

        if isinstance(current, TimeoutError):

            return True

        current = (
            current.__cause__
            or current.__context__
        )

    return False

# Create Gemini model

def create_model(model_name: str):

    return ChatGoogleGenerativeAI(

        model=model_name,

        google_api_key=settings.GEMINI_API_KEY,

        max_output_tokens=4096,

        timeout=30,

        max_retries=settings.GEMINI_MAX_RETRIES
    )

# Model wrapper supporting automatic fallback

class FallbackGeminiModel:

    def __init__(
        self,
        primary_model,
        fallback_model=None
    ):

        self.primary_model = primary_model

        self.fallback_model = fallback_model

    # Normal model invocation

    def invoke(self, *args, **kwargs):

        try:

            return self.primary_model.invoke(
                *args,
                **kwargs
            )

        except Exception as error:

            if (
                self.fallback_model is None

                or not is_retryable_error(error)
            ):

                raise

            logger.warning(
                "Primary Gemini model unavailable. "
                "Switching to fallback model."
            )

            return self.fallback_model.invoke(
                *args,
                **kwargs
            )

    # Support LangChain tool calling

    def bind_tools(self, tools, **kwargs):

        primary = self.primary_model.bind_tools(
            tools,
            **kwargs
        )

        fallback = None

        if self.fallback_model is not None:

            fallback = self.fallback_model.bind_tools(
                tools,
                **kwargs
            )

        return FallbackGeminiModel(
            primary,
            fallback
        )

    # Support Pydantic structured output

    def with_structured_output(
        self,
        schema,
        **kwargs
    ):

        primary = (
            self.primary_model.with_structured_output(
                schema,
                **kwargs
            )
        )

        fallback = None

        if self.fallback_model is not None:

            fallback = (
                self.fallback_model.with_structured_output(
                    schema,
                    **kwargs
                )
            )

        return FallbackGeminiModel(
            primary,
            fallback
        )

# Initialize and cache Gemini models

@lru_cache(maxsize=1)
def get_langchain_model():

    primary_name = settings.GEMINI_MODEL

    fallback_name = settings.GEMINI_FALLBACK_MODEL

    primary = create_model(primary_name)

    fallback = None

    if (
        fallback_name

        and fallback_name != primary_name
    ):

        fallback = create_model(
            fallback_name
        )

    return FallbackGeminiModel(
        primary,
        fallback
    )

# Extract text from Gemini response

def extract_response_text(response) -> str:

    content = response.content

    if isinstance(content, str):

        text = content.strip()

        if text:

            return text

    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, str):

                text_parts.append(item)

            elif isinstance(item, dict):

                text = item.get("text")

                if isinstance(text, str):

                    text_parts.append(text)

        text = "\n".join(text_parts).strip()

        if text:

            return text

    raise ValueError(
        "Gemini returned an empty response."
    )

# Generate normal LangChain response

def generate_langchain_response(
    question: str
) -> str:

    if not question.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    model = get_langchain_model()

    messages = [

        SystemMessage(
            content=SYSTEM_PROMPT
        ),

        HumanMessage(
            content=question
        )
    ]

    response = model.invoke(messages)

    return extract_response_text(response)

# Generate response with custom system prompt

def generate_custom_response(
    system_prompt: str,
    question: str
) -> str:

    if not question.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    model = get_langchain_model()

    messages = [

        SystemMessage(
            content=(
                SYSTEM_PROMPT
                + "\n\n"
                + system_prompt
            )
        ),

        HumanMessage(
            content=question
        )
    ]

    response = model.invoke(messages)

    return extract_response_text(response)
