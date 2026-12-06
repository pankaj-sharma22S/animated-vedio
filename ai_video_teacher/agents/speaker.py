"""
Speaker Agent: Generates natural conversational teacher voiceover.
"""

from pathlib import Path
from ..schemas.video import ScenePlan, SpeakerScene
from ..ollama_client import OllamaClient


class SpeakerAgent:
    """Generates natural teacher spoken narration for a scene."""

    def __init__(self, client: OllamaClient):
        self.client = client
        prompt_path = Path(__file__).parent.parent / "prompts" / "speaker.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")

    async def generate(self, scene: ScenePlan) -> SpeakerScene:
        user_prompt = f"""SCENE:
scene_id: {scene.scene_id}
title: {scene.title}
concept: {scene.concept}
duration: {scene.estimated_duration}s
key_points: {', '.join(scene.key_points)}

Generate conversational spoken teacher voiceover for this scene."""

        raw_json = await self.client.generate_json(self.system_prompt, user_prompt)
        return SpeakerScene.model_validate(raw_json)
