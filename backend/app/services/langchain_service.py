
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

from app.prompts.travel_prompts import (
    SYSTEM_PROMPT
)

logger = logging.getLogger(__name__)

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