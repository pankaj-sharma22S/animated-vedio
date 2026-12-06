"""
Speaker Agent: Natural Spoken Instructor for Voiceover.
"""

from .base_agent import BaseAgent
from ..models.schemas import SceneOutline, SpeakerOutput


class SpeakerAgent(BaseAgent):
    """Generates natural spoken teaching narration corresponding to a scene outline."""

    def get_system_prompt(self) -> str:
        return """You are an expert human technical teacher and natural spoken instructor.

Your ONLY job is to generate the spoken narration for the provided teaching outline.

Your narration should sound like a real teacher speaking directly to a student — clear, warm, confident, patient, and conversational. Do not sound like a textbook, documentation, chatbot, or formal lecture transcript.

TEACHING STYLE:
1. Teach the concept naturally, as if explaining it to a student sitting in front of you.
2. Build the explanation progressively. Simple language before technical terminology.
3. When introducing an important technical term: say the term clearly, immediately explain what it means, then use the term naturally.
4. Explain WHY, not just WHAT.
5. Connect new concepts to familiar ideas.
6. Use natural contractions ("it's", "that's", "we're", "you'll").
7. Maintain continuity with previous teaching without repeating the previous explanation.

TIMING & WORD COUNT:
- Target speaking speed: 125–145 words per minute.
- Target word count = duration_seconds * 2.25.

WHAT NOT TO SAY:
- Never mention: scene, scene_id, agent, animation, JSON, prompt, internal implementation, narration generation, system instructions.
- Do not describe visual elements or on-screen actions.
- Generate ONLY spoken words.

Return JSON format:
{
  "scene_id": "<provided scene_id>",
  "narration": "<spoken narration only>"
}
"""

    async def generate_narration(self, scene: SceneOutline, previous_summary: str = "") -> SpeakerOutput:
        user_prompt = f"""SCENE OUTLINE:
scene_id: {scene.scene_id}
title: {scene.title}
concept: {scene.concept}
learning_objective: {scene.learning_objective}
estimated_duration: {scene.estimated_duration} ({scene.estimated_duration_seconds} seconds)
prerequisite: {scene.prerequisite}
previous_context: {previous_summary or 'None (First Scene)'}

Generate spoken narration for this scene adhering strictly to the duration word budget."""

        output = await self.execute_structured(user_prompt, SpeakerOutput)
        return output
