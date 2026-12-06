"""
Writer Agent: Educational visual typography designer.
"""

from pathlib import Path
from ..schemas.video import ScenePlan, WriterScene, TextAction
from ..ollama_client import OllamaClient


class WriterAgent:
    """Generates concise on-screen textual anchors and labels."""

    def __init__(self, client: OllamaClient):
        self.client = client
        prompt_path = Path(__file__).parent.parent / "prompts" / "writer.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")

    async def generate(self, scene: ScenePlan) -> WriterScene:
        user_prompt = f"""SCENE:
scene_id: {scene.scene_id}
title: {scene.title}
concept: {scene.concept}
duration: {scene.estimated_duration}s

Select minimum useful text anchors (1-7 words per element)."""

        raw_json = await self.client.generate_json(self.system_prompt, user_prompt)
        
        if isinstance(raw_json, dict):
            raw_json["scene_id"] = raw_json.get("scene_id", scene.scene_id)
            return WriterScene.model_validate(raw_json)

        return WriterScene(
            scene_id=scene.scene_id,
            text_actions=[
                TextAction(
                    id=f"T_{scene.scene_id}",
                    text=scene.title,
                    action="WRITE",
                    position="top-center",
                )
            ]
        )
