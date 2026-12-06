"""
Base agent architecture with schema validation and error retry handling.
"""

from abc import ABC, abstractmethod
from typing import Type, TypeVar, Any
from pydantic import BaseModel
from ..providers.llm_provider import LLMProvider

T = TypeVar("T", bound=BaseModel)


class BaseAgent(ABC):
    """Base class for all multi-agent video generation agents."""

    def __init__(self, provider: LLMProvider, max_retries: int = 3):
        self.provider = provider
        self.max_retries = max_retries

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the immutable system prompt enforcing the persona and rules."""
        pass

    async def execute_structured(self, user_prompt: str, schema_class: Type[T]) -> T:
        """Execute inference against the LLM provider and validate with Pydantic."""
        system_prompt = self.get_system_prompt()
        last_error: Exception = None

        for attempt in range(self.max_retries):
            try:
                raw_json = await self.provider.generate_json(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    schema_class=schema_class
                )
                
                # Check if wrapped in root object
                if isinstance(raw_json, dict) and schema_class.__name__.lower() in raw_json:
                    raw_json = raw_json[schema_class.__name__.lower()]
                    
                return schema_class.model_validate(raw_json)
            except Exception as e:
                last_error = e
                # Augment prompt on retry with error feedback
                user_prompt += f"\n\n[Validation Error on attempt {attempt+1}]: {str(e)}. Please correct the output structure."

        raise RuntimeError(f"Agent failed after {self.max_retries} attempts: {last_error}")
