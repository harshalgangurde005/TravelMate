
import logging

from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.config import settings
from app.prompts.travel_prompts import SYSTEM_PROMPT


logger = logging.getLogger(__name__)


# Initialize LangChain Gemini model

@lru_cache(maxsize=1)
def get_langchain_model():

    model = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=0.7,
        max_output_tokens=4096,
        timeout=30,
        max_retries=settings.GEMINI_MAX_RETRIES
    )

    logger.info(
        "LangChain Gemini model initialized: %s",
        settings.GEMINI_MODEL
    )

    return model


# Extract text from AI response

def extract_response_text(response) -> str:

    content = response.content

    if isinstance(content, str):
        text = content

    elif isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, str):
                text_parts.append(item)

            elif isinstance(item, dict):

                if item.get("type") == "text":
                    text_parts.append(
                        item.get("text", "")
                    )

        text = "\n".join(text_parts)

    else:
        text = ""

    if not text.strip():
        raise RuntimeError(
            "Empty response from LangChain Gemini."
        )

    return text.strip()


# Generate a simple AI response

def generate_langchain_response(
    question: str
) -> str:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    model = get_langchain_model()

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=question.strip())
    ]

    response = model.invoke(messages)

    logger.info(
        "LangChain response generated successfully"
    )

    return extract_response_text(response)


# Generate response using custom instructions

def generate_custom_response(
    system_prompt: str,
    question: str
) -> str:

    if not system_prompt or not system_prompt.strip():
        raise ValueError("System prompt cannot be empty.")

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    model = get_langchain_model()

    messages = [
        SystemMessage(
            content=SYSTEM_PROMPT + "\n\n" + system_prompt
        ),
        HumanMessage(content=question.strip())
    ]

    response = model.invoke(messages)

    return extract_response_text(response)
