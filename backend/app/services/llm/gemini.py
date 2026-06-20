import google.generativeai as genai
from .base import LLMBase
from ...config import settings


class GeminiLLM(LLMBase):
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)

    async def complete(self, system: str, user: str) -> str:
        prompt = f"{system}\n\n{user}"
        resp = await self.model.generate_content_async(prompt)
        return resp.text
