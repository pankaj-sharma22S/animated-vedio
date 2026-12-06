"""
Unit tests for individual specialized agents and merger.
"""

import pytest
from src.providers.llm_provider import MockProvider
from src.agents.outline_agent import OutlineAgent
from src.agents.speaker_agent import SpeakerAgent
from src.agents.writer_agent import WriterAgent
from src.agents.visual_agent import VisualAgent
from src.agents.merger_agent import MergerAgent
from src.models.schemas import SceneOutline


@pytest.mark.asyncio
async def test_outline_agent():
    provider = MockProvider()
    agent = OutlineAgent(provider)
    scenes = await agent.generate_curriculum("Distributed Systems")
    assert len(scenes) >= 3
    assert scenes[0].scene_id == "S1"


@pytest.mark.asyncio
async def test_speaker_agent():
    provider = MockProvider()
    agent = SpeakerAgent(provider)
    scene = SceneOutline(
        scene_id="S1",
        title="Intro",
        concept="Basics",
        learning_objective="Objective",
        estimated_duration="35s",
    )
    speaker_out = await agent.generate_narration(scene)
    assert speaker_out.scene_id == "S1"
    assert len(speaker_out.narration) > 20
    assert speaker_out.word_count > 0


@pytest.mark.asyncio
async def test_writer_agent():
    provider = MockProvider()
    agent = WriterAgent(provider)
    scene = SceneOutline(
        scene_id="S1",
        title="Intro",
        concept="Basics",
        learning_objective="Objective",
        estimated_duration="35s",
    )
    writer_out = await agent.generate_text_overlays(scene)
    assert writer_out.scene_id == "S1"
    assert len(writer_out.text_elements) > 0
    assert writer_out.text_elements[0].action in ["WRITE", "FADE_IN", "FADE_OUT", "HIGHLIGHT", "TRANSFORM", "REPLACE", "MOVE"]


@pytest.mark.asyncio
async def test_visual_agent():
    provider = MockProvider()
    agent = VisualAgent(provider, theme="dark")
    scene = SceneOutline(
        scene_id="S1",
        title="Intro",
        concept="Basics",
        learning_objective="Objective",
        estimated_duration="35s",
    )
    visual_out = await agent.generate_visuals(scene)
    assert visual_out.scene_id == "S1"
    assert len(visual_out.visual_actions) > 0
    assert visual_out.visual_actions[0].action in [
        "CREATE_TEXT", "WRITE_TEXT", "CREATE_CIRCLE", "CREATE_RECTANGLE",
        "CREATE_LINE", "CREATE_ARROW", "CREATE_DOT", "CREATE_DIAGRAM",
        "MOVE", "TRANSFORM", "HIGHLIGHT", "CHANGE_COLOR", "REMOVE",
        "FADE_IN", "FADE_OUT", "DRAW_PATH", "ZOOM", "WAIT"
    ]


@pytest.mark.asyncio
async def test_merger_agent():
    provider = MockProvider()
    outline_agent = OutlineAgent(provider)
    speaker_agent = SpeakerAgent(provider)
    writer_agent = WriterAgent(provider)
    visual_agent = VisualAgent(provider)
    merger = MergerAgent()

    scenes = await outline_agent.generate_curriculum("Test Topic")
    scene = scenes[0]
    
    speaker_out = await speaker_agent.generate_narration(scene)
    writer_out = await writer_agent.generate_text_overlays(scene)
    visual_out = await visual_agent.generate_visuals(scene)

    merged = merger.merge_scene(scene, speaker_out, writer_out, visual_out)
    assert merged.scene_id == "S1"
    assert merged.actual_duration_seconds > 0
    assert len(merged.sync_layers) > 0
