import os
from typing import Any
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        timeout=30,
        max_retries=0,
    )


def clean_model_content(content: Any) -> str:
    """Extract learner-facing text from Gemini's text blocks only."""
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") in (None, "text"):
                value = item.get("text")
                if value:
                    parts.append(str(value))
        text = "\n".join(parts)
    elif isinstance(content, dict):
        text = str(content.get("text", ""))
    else:
        text = str(content)

    # Some providers encode newlines as literal backslash-n characters.
    return text.replace("\\r\\n", "\n").replace("\\n", "\n").strip()


def generate_response(prompt: str):
    try:
        llm = get_llm()
        return clean_model_content(llm.invoke(prompt).content)
    except Exception as error:
        return "I’m having trouble connecting right now. Please try again in a moment."
