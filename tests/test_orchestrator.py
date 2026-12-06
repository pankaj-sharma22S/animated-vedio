"""
Integration tests for the VideoPipelineOrchestrator and Exporters.
"""

import pytest
from src.providers.llm_provider import MockProvider
from src.pipeline.orchestrator import VideoPipelineOrchestrator
from src.exporters.manim_exporter import ManimExporter
from src.exporters.html_exporter import HTMLExporter


@pytest.mark.asyncio
async def test_full_pipeline_orchestration():
    events_log = []
    def on_event(ev, payload):
        events_log.append(ev)

    orchestrator = VideoPipelineOrchestrator(
        provider=MockProvider(),
        on_event=on_event,
    )
    
    manifest = await orchestrator.run(
        topic="Multi-Agent Pipeline Architecture",
        learning_goal="Understand multi-agent concurrency",
    )

    assert manifest.topic == "Multi-Agent Pipeline Architecture"
    assert len(manifest.scenes) >= 3
    assert manifest.total_duration_seconds > 0
    assert "outline_completed" in events_log
    assert "fan_out_started" in events_log
    assert "fan_out_completed" in events_log
    assert "scene_merged" in events_log


@pytest.mark.asyncio
async def test_exporters():
    orchestrator = VideoPipelineOrchestrator(provider=MockProvider())
    manifest = await orchestrator.run(topic="Test Topic")

    # Manim exporter test
    manim_exporter = ManimExporter()
    manim_code = manim_exporter.export_to_code(manifest)
    assert "from manim import *" in manim_code
    assert "class Scene_S1(Scene):" in manim_code

    # HTML exporter test
    html_exporter = HTMLExporter()
    html_doc = html_exporter.export_to_html(manifest)
    assert "<!DOCTYPE html>" in html_doc
    assert manifest.topic in html_doc
    assert "speechSynthesis" in html_doc
