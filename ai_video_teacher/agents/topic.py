"""
Topic Analyzer Agent: Creates pedagogical multi-scene lesson plans.
"""

from pathlib import Path
from ..schemas.video import TopicPlan
from ..ollama_client import OllamaClient


class TopicAnalyzer:
    """Decomposes a user topic into ordered subtopics and visual scene goals."""

    def __init__(self, client: OllamaClient):
        self.client = client
        prompt_path = Path(__file__).parent.parent / "prompts" / "topic.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")

    async def analyze(self, topic: str) -> TopicPlan:
        user_prompt = f"TOPIC: {topic}\nAnalyze this topic and output a complete structured curriculum."
        raw_json = await self.client.generate_json(self.system_prompt, user_prompt)
        return TopicPlan.model_validate(raw_json)
