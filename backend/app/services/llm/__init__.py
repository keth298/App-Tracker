from ...config import settings
from .base import LLMBase
from .groq import GroqLLM
from .gemini import GeminiLLM


def get_llm() -> LLMBase:
    if settings.llm_provider == "gemini":
        return GeminiLLM()
    return GroqLLM()
