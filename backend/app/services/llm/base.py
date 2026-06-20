from abc import ABC, abstractmethod


class LLMBase(ABC):
    @abstractmethod
    async def complete(self, system: str, user: str) -> str: ...
