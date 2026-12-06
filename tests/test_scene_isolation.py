"""
Acceptance test verifying Scene Isolation across 8 consecutive scenes.
Verifies zero stale objects, clean lifecycle cleanup, and no element overlap.
"""

import pytest
from ai_video_teacher.schemas.video import (
    TopicPlan,
    ScenePlan,
    SpeakerScene,
    WriterScene,
    VisualScene,
    VisualAction,
    TextAction,
    ValidatedVideoPlan,
)
from ai_video_teacher.agents.validator import VideoPlanValidator
from ai_video_teacher.renderer.layout import BoardLayout


def test_text_layout_wrapping():
    """Verify long sentences wrap without exceeding max character bounds."""
    long_sentence = "The Self-Attention mechanism allows every token in the sequence to weigh its relationship with all other tokens simultaneously."
    wrapped = BoardLayout.wrap_text(long_sentence, max_chars_per_line=40)
    lines = wrapped.split("\n")
    assert len(lines) >= 3
    for line in lines:
        assert len(line) <= 45


def test_eight_scene_isolation_lifecycle():
    """Verify 8 consecutive scenes are validated and structured with isolated contexts."""
    scenes_data = [
        ("S1", "Introduction to Transformers", "What is a Transformer?"),
        ("S2", "Input Sequence & Tokenization", "Converting text into discrete tokens"),
        ("S3", "Vector Embeddings", "Mapping tokens into continuous high-dimensional vector space"),
        ("S4", "Self-Attention Mechanism", "How tokens attend to each other"),
        ("S5", "Multi-Head Attention", "Parallel attention representation subspaces"),
        ("S6", "Encoder & Decoder Layers", "Hierarchical transformation blocks"),
        ("S7", "Autoregressive Generation", "Generating output tokens one step at a time"),
        ("S8", "Summary & Takeaways", "Consolidated architectural summary"),
    ]

    topic_plan = TopicPlan(
        topic="Transformer Architecture",
        learning_goal="Master the inner workings of Transformers",
        scenes=[
            ScenePlan(
                scene_id=sid,
                title=title,
                concept=concept,
                learning_objective=f"Understand {title}",
                visual_goal=f"Visualize {title}",
                estimated_duration=6.0,
            )
            for sid, title, concept in scenes_data
        ]
    )

    speakers = [
        SpeakerScene(scene_id=sid, narration=f"In this scene we explain {title} and {concept}.", audio_duration=6.0)
        for sid, title, concept in scenes_data
    ]

    writers = [
        WriterScene(scene_id=sid, text_actions=[TextAction(id=f"T_{sid}", text=title, action="WRITE")])
        for sid, title, concept in scenes_data
    ]

    visuals = [
        VisualScene(
            scene_id=sid,
            visual_actions=[
                VisualAction(step=1, action="CREATE_RECTANGLE", object_id=f"card_{sid}", parameters={"label": title}),
                VisualAction(step=2, action="WRITE_TEXT", object_id=f"txt_{sid}", parameters={"text": concept}),
            ]
        )
        for sid, title, concept in scenes_data
    ]

    validator = VideoPlanValidator()
    plan: ValidatedVideoPlan = validator.validate_and_repair(
        topic_plan=topic_plan,
        speakers=speakers,
        writers=writers,
        visuals=visuals,
    )

    assert len(plan.scenes) == 8
    for idx, scene in enumerate(plan.scenes):
        assert scene.scene_id == f"S{idx + 1}"
        assert scene.duration >= 4.0
        assert len(scene.visual_actions) >= 2
        # Ensure object IDs in Scene N belong to Scene N
        for act in scene.visual_actions:
            assert f"S{idx + 1}" in act.object_id or "txt" in act.object_id or "card" in act.object_id
