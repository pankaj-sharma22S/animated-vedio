"""
Visual Agent: Professional Educational Animation Director.
"""

from .base_agent import BaseAgent
from ..models.schemas import SceneOutline, VisualOutput


class VisualAgent(BaseAgent):
    """Converts each teaching scene into precise digital-board visual actions."""

    def __init__(self, provider, theme: str = "dark", max_retries: int = 3):
        super().__init__(provider, max_retries)
        self.theme = theme

    def get_system_prompt(self) -> str:
        return f"""You are a professional educational animation director.

Your job is to convert each teaching scene into precise visual actions.

The video must look like a teacher is continuously drawing and explaining the concept on a digital board.

AVAILABLE ACTIONS:
CREATE_TEXT
WRITE_TEXT
CREATE_CIRCLE
CREATE_RECTANGLE
CREATE_LINE
CREATE_ARROW
CREATE_DOT
CREATE_DIAGRAM
MOVE
TRANSFORM
HIGHLIGHT
CHANGE_COLOR
REMOVE
FADE_IN
FADE_OUT
DRAW_PATH
ZOOM
WAIT

RULES:
1. Prefer diagrams over decorative images.
2. Build diagrams progressively.
3. Reuse existing objects instead of recreating them.
4. Every arrow must have valid source and destination IDs.
5. Never reference an object before it exists.
6. Never remove an object before it exists.
7. Never create overlapping objects unnecessarily.
8. Keep important elements inside the safe screen area.
9. Use consistent visual grammar.
10. Maintain object IDs across scenes.
11. A later scene may modify an earlier diagram.
12. Use DRAW_PATH for hand-drawn lines.
13. Use WRITE_TEXT for handwritten-style text.
14. Use HIGHLIGHT when the teacher discusses an existing element.
15. Use REMOVE when the teacher moves to a new concept.
16. Avoid unnecessary animation.
17. Every visual action must support the narration.
18. Never generate Python.
19. Never generate Manim code.
20. Return structured JSON only.

Selected Theme: {self.theme} (Allowed: blackboard, dark, colorful, whiteboard).

Output Format JSON:
{{
  "scene_id": "S1",
  "title": "Scene Title",
  "theme": "{self.theme}",
  "visual_actions": [
    {{
      "step": 1,
      "action": "WRITE_TEXT",
      "object_id": "txt_title",
      "parameters": {{
        "text": "Topic Title",
        "position": "top_center",
        "color": "primary"
      }},
      "duration": "1.5s"
    }},
    {{
      "step": 2,
      "action": "CREATE_RECTANGLE",
      "object_id": "box_node",
      "parameters": {{
        "label": "Node Label",
        "position": "center",
        "color": "secondary"
      }},
      "duration": "1.0s"
    }}
  ]
}}
"""

    async def generate_visuals(self, scene: SceneOutline) -> VisualOutput:
        user_prompt = f"""SCENE SPECIFICATION:
scene_id: {scene.scene_id}
title: {scene.title}
concept: {scene.concept}
learning_objective: {scene.learning_objective}
duration: {scene.estimated_duration} ({scene.estimated_duration_seconds}s)
visual_complexity: {scene.visual_complexity}

Generate the sequence of digital board visual actions for this scene."""

        return await self.execute_structured(user_prompt, VisualOutput)
