"""
Data schemas for AI Technical Teaching Video Generator.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator


class ScenePlan(BaseModel):
    """Subtopic teaching scene plan from Topic Analyzer."""
    scene_id: str = Field(default="S1", description="S1, S2, S3...")
    title: str = Field(default="Scene Title", description="Scene title")
    concept: str = Field(default="Core Concept", description="Core concept taught")
    learning_objective: str = Field(default="Understand concept", description="Learning goal")
    prerequisites: List[str] = Field(default_factory=list)
    key_points: List[str] = Field(default_factory=list)
    example: Optional[str] = None
    visual_goal: str = Field(default="Illustrate concept", description="Visual goal")
    estimated_duration: float = Field(default=30.0)


class TopicPlan(BaseModel):
    """Complete curriculum from Topic Analyzer."""
    topic: str
    learning_goal: str = "Master the topic"
    difficulty: str = "Intermediate"
    scenes: List[ScenePlan] = Field(default_factory=list)


class SpeakerScene(BaseModel):
    """Spoken narration for a single scene."""
    scene_id: str = "S1"
    narration: str = "In this section, we examine the fundamental mechanics."
    word_count: int = 0
    audio_duration: float = 0.0

    def model_post_init(self, __context: Any) -> None:
        words = self.narration.split()
        self.word_count = len(words)
        if self.audio_duration <= 0:
            self.audio_duration = round(self.word_count / 2.25, 2)


class TextAction(BaseModel):
    """Visual text on screen."""
    id: str = "T1"
    text: str = "Core Concept"
    action: str = "WRITE"
    font_role: str = "label"
    color_role: str = "yellow"
    position: str = "top-center"
    start_relation: str = "scene_start"
    duration: str = "1.0s"

    @field_validator("action", mode="before")
    @classmethod
    def normalize_text_action(cls, v: Any) -> str:
        v_str = str(v).upper().strip()
        valid = {"WRITE", "FADE_IN", "FADE_OUT", "HIGHLIGHT", "TRANSFORM", "REPLACE", "MOVE"}
        if v_str in valid:
            return v_str
        if "FADE" in v_str:
            return "FADE_IN"
        if "HIGH" in v_str:
            return "HIGHLIGHT"
        return "WRITE"


class WriterScene(BaseModel):
    """Writer output for a scene."""
    scene_id: str = "S1"
    text_actions: List[TextAction] = Field(default_factory=list)


class VisualAction(BaseModel):
    """Digital board visual action for Chief Visual Director."""
    step: int = 1
    action: str = "CREATE_RECTANGLE"
    object_id: Optional[str] = "board"
    parameters: Dict[str, Any] = Field(default_factory=dict)
    start: Optional[str] = "0.0s"
    duration: str = "1.0s"

    @field_validator("action", mode="before")
    @classmethod
    def normalize_action(cls, v: Any) -> str:
        act = str(v).upper().strip()
        valid_actions = {
            "CREATE_TEXT", "WRITE_TEXT", "CREATE_CIRCLE", "CREATE_RECTANGLE",
            "CREATE_LINE", "CREATE_ARROW", "CREATE_DOT", "CREATE_GROUP",
            "CREATE_DIAGRAM", "DRAW_PATH", "MOVE", "TRANSFORM", "HIGHLIGHT",
            "CHANGE_COLOR", "CHANGE_SIZE", "FADE_IN", "FADE_OUT", "REMOVE",
            "ZOOM", "PAN", "DATA_FLOW", "PULSE", "WAIT"
        }
        if act in valid_actions:
            return act
        
        # Smart aliases
        if "DIAGRAM" in act or "SYSTEM" in act or "PIPELINE" in act or "SPACE" in act or "MATRIX" in act:
            return "CREATE_DIAGRAM"
        if "FLOW" in act or "STREAM" in act or "SIGNAL" in act:
            return "DATA_FLOW"
        if "PULSE" in act or "GLOW" in act:
            return "PULSE"
        if "TABLE" in act or "GRID" in act or "BOX" in act or "CONTAINER" in act or "NODE" in act:
            return "CREATE_RECTANGLE"
        if "TEXT" in act or "LABEL" in act or "TITLE" in act or "FORMULA" in act:
            return "WRITE_TEXT"
        if "ARROW" in act or "CONNECT" in act or "POINT" in act:
            return "CREATE_ARROW"
        if "CIRCLE" in act or "DOT" in act or "TOKEN" in act:
            return "CREATE_CIRCLE"
        if "LINE" in act or "PATH" in act:
            return "DRAW_PATH"
        if "HIGH" in act:
            return "HIGHLIGHT"
        if "WAIT" in act or "PAUSE" in act:
            return "WAIT"
        if "FADE" in act:
            return "FADE_IN"
        if "DELETE" in act or "CLEAR" in act or "REMOVE" in act:
            return "REMOVE"

        return "CREATE_RECTANGLE"

    def model_post_init(self, __context: Any) -> None:
        if not self.object_id:
            self.object_id = f"obj_{self.step}"


class VisualScene(BaseModel):
    """Visual director output for a scene."""
    scene_id: str = "S1"
    visual_grammar: str = "ARCHITECTURE"
    visual_actions: List[VisualAction] = Field(default_factory=list)


class ValidatedScene(BaseModel):
    """Consolidated and validated scene ready for rendering."""
    scene_id: str
    duration: float
    narration: str
    audio_path: Optional[str] = None
    text_actions: List[TextAction] = Field(default_factory=list)
    visual_actions: List[VisualAction] = Field(default_factory=list)


class ValidatedVideoPlan(BaseModel):
    """Master production plan for continuous video rendering."""
    topic: str
    theme: str = "dark"
    total_duration: float = 0.0
    scenes: List[ValidatedScene] = Field(default_factory=list)
