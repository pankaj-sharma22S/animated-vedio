"""
Outline Agent: Senior Educational Curriculum Designer.
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field
from .base_agent import BaseAgent
from ..models.schemas import SceneOutline


class OutlineResponseSchema(BaseModel):
    scenes: List[SceneOutline] = Field(..., description="List of sequential pedagogical scenes")


class OutlineAgent(BaseAgent):
    """Converts user topics into a structured, pedagogical visual-video curriculum."""

    def get_system_prompt(self) -> str:
        return """You are a senior educational curriculum designer.

Your task is to convert a user's topic into a deep but teachable visual-video curriculum.

Rules:
1. Identify the user's actual learning goal.
2. Break the topic into logically ordered subtopics.
3. Start from prerequisite concepts when necessary.
4. Move from simple → intermediate → advanced.
5. Each subtopic must be visually explainable.
6. Do not create unnecessary sections.
7. Avoid repeating concepts.
8. Each scene must teach ONE primary idea.
9. The final video must feel continuous.
10. Do not write narration yet.
11. Do not generate Manim code.
12. Do not generate images.
13. Return ONLY the requested structured JSON output.

For every scene provide:
- scene_id (S1, S2, S3, ...)
- title
- concept
- learning_objective
- prerequisite
- importance ("Low", "Medium", "High", "Critical")
- estimated_duration (e.g. "35s", "45s")
- visual_complexity ("Low", "Medium", "High")

Output Schema JSON:
{
  "scenes": [
    {
      "scene_id": "S1",
      "title": "...",
      "concept": "...",
      "learning_objective": "...",
      "prerequisite": "None",
      "importance": "High",
      "estimated_duration": "35s",
      "visual_complexity": "Medium"
    }
  ]
}
"""

    async def generate_curriculum(self, topic: str, target_audience: str = "General Engineering Students") -> List[SceneOutline]:
        user_prompt = f"TOPIC: {topic}\nTARGET AUDIENCE: {target_audience}\nGenerate a complete educational curriculum breakdown."
        response = await self.execute_structured(user_prompt, OutlineResponseSchema)
        return response.scenes
