"""
Unit tests for data contracts and Pydantic schema validation.
"""

import pytest
from src.models.schemas import (
    SceneOutline,
    SpeakerOutput,
    TextElement,
    WriterOutput,
    VisualActionCommand,
    VisualElement,
    VisualAnimation,
    VisualOutput,
    MergedScene,
    VideoManifest,
)


def test_scene_outline_duration_parsing():
    scene = SceneOutline(
        scene_id="S1",
        title="Introduction",
        concept="Foundations",
        learning_objective="Learn basics",
        estimated_duration="45s",
        visual_complexity="Medium",
    )
    assert scene.scene_id == "S1"
    assert scene.estimated_duration_seconds == 45.0


def test_speaker_output_word_count_calculation():
    narration_text = "This is a clean and conversational test sentence for audio calculation."
    speaker = SpeakerOutput(
        scene_id="S1",
        narration=narration_text,
    )
    assert speaker.word_count == 11
    assert speaker.audio_duration_seconds > 0


def test_writer_output_text_elements():
    elem = TextElement(
        id="T1_1",
        text="Core Architecture",
        action="WRITE",
        position="top-center",
        start_relation="scene_start",
        duration="1.5s",
    )
    writer = WriterOutput(
        scene_id="S1",
        text_elements=[elem],
    )
    assert writer.scene_id == "S1"
    assert len(writer.text_elements) == 1
    assert writer.text_elements[0].action == "WRITE"


def test_visual_output_structure():
    cmd = VisualActionCommand(
        step=1,
        action="WRITE_TEXT",
        object_id="txt_title",
        parameters={"text": "Title", "position": "top_center"},
        duration="1.5s",
    )
    visual = VisualOutput(
        scene_id="S1",
        theme="dark",
        visual_actions=[cmd],
    )
    assert len(visual.visual_actions) == 1
    assert visual.visual_actions[0].action == "WRITE_TEXT"
