"""
Visual Agent: Professional educational animation director.
"""

from pathlib import Path
from ..schemas.video import ScenePlan, VisualScene, VisualAction
from ..ollama_client import OllamaClient


class VisualAgent:
    """Converts a teaching scene into digital-board visual action primitives."""

    def __init__(self, client: OllamaClient):
        self.client = client
        prompt_path = Path(__file__).parent.parent / "prompts" / "visual.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")

    async def generate(self, scene: ScenePlan) -> VisualScene:
        user_prompt = f"""SCENE:
scene_id: {scene.scene_id}
title: {scene.title}
concept: {scene.concept}
visual_goal: {scene.visual_goal}
duration: {scene.estimated_duration}s

Generate the digital-board visual action commands."""

        raw_json = await self.client.generate_json(self.system_prompt, user_prompt)
        
        # Normalize raw JSON if needed
        if isinstance(raw_json, dict):
            actions_raw = raw_json.get("visual_actions", [])
            for i, act in enumerate(actions_raw):
                if isinstance(act, dict):
                    if not act.get("object_id"):
                        act["object_id"] = f"act_{scene.scene_id}_{i+1}"
                    if not act.get("step"):
                        act["step"] = i + 1
                    if not act.get("duration"):
                        act["duration"] = "1.0s"
            raw_json["scene_id"] = raw_json.get("scene_id", scene.scene_id)
            try:
                return VisualScene.model_validate(raw_json)
            except Exception:
                pass

        return VisualScene(
            scene_id=scene.scene_id,
            visual_actions=[
                VisualAction(
                    step=1,
                    action="WRITE_TEXT",
                    object_id=f"txt_{scene.scene_id}",
                    parameters={"text": scene.title, "position": "top_center"},
                    duration="1.2s",
                )
            ]
        )
