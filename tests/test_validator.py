"""
Unit tests for VideoPlanValidator.
"""

import pytest
from src.providers.llm_provider import MockProvider
from src.pipeline.orchestrator import VideoPipelineOrchestrator
from src.agents.validator_agent import VideoPlanValidator


@pytest.mark.asyncio
async def test_validator_success():
    orchestrator = VideoPipelineOrchestrator(provider=MockProvider())
    manifest = await orchestrator.run(
        topic="Multi-Agent Systems",
        learning_goal="Learn multi-agent workflows",
    )
    
    assert manifest.validated_plan is not None
    assert manifest.validated_plan.validation.valid is True
    assert len(manifest.validated_plan.validation.errors) == 0
    assert len(manifest.validated_plan.video.scenes) >= 3


def test_validator_arrow_missing_source():
    from src.models.schemas import (
        MergedScene,
        SceneOutline,
        SpeakerOutput,
        WriterOutput,
        VisualOutput,
        VisualActionCommand,
    )
    validator = VideoPlanValidator()
    
    scene = MergedScene(
        scene_id="S1",
        title="Test Scene",
        target_duration_seconds=30.0,
        actual_duration_seconds=30.0,
        speaker=SpeakerOutput(scene_id="S1", narration="Valid narration words here for student."),
        writer=WriterOutput(scene_id="S1"),
        visual=VisualOutput(
            scene_id="S1",
            visual_actions=[
                VisualActionCommand(
                    step=1,
                    action="CREATE_ARROW",
                    object_id="arr1",
                    parameters={"source_id": "ghost_source", "destination_id": "ghost_dest"},
                    duration="1.0s",
                )
            ],
        ),
    )
    
    plan = validator.validate_and_compile(topic="Test", theme="dark", merged_scenes=[scene])
    assert plan.validation.valid is False
    assert any("ghost_source" in err for err in plan.validation.errors)
