"""
Writer Agent: Educational Visual Typography Designer.
"""

from .base_agent import BaseAgent
from ..models.schemas import SceneOutline, WriterOutput


class WriterAgent(BaseAgent):
    """Decides on-screen visual typography, text elements, and animated text actions."""

    def get_system_prompt(self) -> str:
        return """You are an educational visual typography designer.

Your job is ONLY to decide what text should appear on screen.

For every scene:
- Identify the minimum useful text.
- Never copy the entire narration.
- Use keywords, labels, formulas, short phrases.
- Keep text readable.
- Prefer 1–7 words per visual text element.
- Use titles when necessary.
- Use labels for diagram components.
- Use equations when they improve understanding.
- Do not create voice narration.
- Do not create diagrams.
- Do not create images.
- Do not generate Manim code.

Available writing actions:
WRITE
FADE_IN
FADE_OUT
HIGHLIGHT
TRANSFORM
REPLACE
MOVE

Every element requires:
- id
- text
- action
- position
- start_relation
- duration

Never invent a scene_id.
Use the supplied scene IDs exactly.

Return ONLY structured JSON in this format:
{
  "scene_id": "S1",
  "text_elements": [
    {
      "id": "T1_1",
      "text": "The Monolithic Bottleneck",
      "action": "WRITE",
      "position": "top-center",
      "start_relation": "scene_start",
      "duration": "1.5s"
    }
  ]
}
"""

    async def generate_text_overlays(self, scene: SceneOutline) -> WriterOutput:
        user_prompt = f"""SCENE SPECIFICATION:
scene_id: {scene.scene_id}
title: {scene.title}
concept: {scene.concept}
learning_objective: {scene.learning_objective}
duration: {scene.estimated_duration} ({scene.estimated_duration_seconds}s)
visual_complexity: {scene.visual_complexity}

Design the visual text elements and typography actions for this scene."""

        return await self.execute_structured(user_prompt, WriterOutput)
