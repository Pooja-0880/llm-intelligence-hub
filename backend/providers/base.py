from abc import ABC, abstractmethod
from typing import Any

class BaseLLMProvider(ABC):
    
    @abstractmethod
    async def generate(self, prompt:str) -> dict[str, Any]:
        """
        Generate a response using an LLM. 
        
        Every LLM provider must implement this method.
        """
        pass
    
    