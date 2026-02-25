"""
LLM client factory for Chidinma AI Assistant.
Supports OpenAI and Ollama backends.
"""

import os
from enum import Enum
from typing import Optional

from openai import OpenAI


class LLMProvider(str, Enum):
    OPENAI = "openai"
    OLLAMA = "ollama"


MODEL_MAP = {
    LLMProvider.OPENAI: "gpt-4o-mini",
    LLMProvider.OLLAMA: "llama3.2",
}


def initialize_client(provider: LLMProvider = LLMProvider.OPENAI) -> OpenAI:
    """Return an OpenAI-compatible client for the chosen provider."""
    if provider == LLMProvider.OLLAMA:
        return OpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama",
        )
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        raise EnvironmentError(
            "OPENAI_API_KEY is not set. Please add it to your .env file."
        )
    return OpenAI(api_key=api_key)


def get_model_name(provider: LLMProvider) -> str:
    """Return the model string for the given provider."""
    return MODEL_MAP[provider]
