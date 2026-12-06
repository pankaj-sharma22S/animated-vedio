"""
Asynchronous Pipeline Orchestrator executing the Fan-Out multi-agent architecture.
"""

import asyncio
from typing import List, Optional, Callable, Dict, Any
from ..providers.llm_provider import LLMProvider, MockProvider
from ..models.schemas import SceneOutline, VideoManifest, MergedScene, FinalValidatedPlan
from ..agents.outline_agent import OutlineAgent
from ..agents.speaker_agent import SpeakerAgent
from ..agents.writer_agent import WriterAgent
from ..agents.visual_agent import VisualAgent
from ..agents.merger_agent import MergerAgent
from ..agents.validator_agent import VideoPlanValidator


class VideoPipelineOrchestrator:
    """Coordinates the full Multi-Agent Video Generation lifecycle."""

    def __init__(
        self,
        provider: Optional[LLMProvider] = None,
        theme: str = "dark",
        on_event: Optional[Callable[[str, Dict[str, Any]], None]] = None,
    ):
        self.provider = provider or MockProvider()
        self.theme = theme
        self.outline_agent = OutlineAgent(self.provider)
        self.speaker_agent = SpeakerAgent(self.provider)
        self.writer_agent = WriterAgent(self.provider)
        self.visual_agent = VisualAgent(self.provider, theme=theme)
        self.merger_agent = MergerAgent()
        self.validator_agent = VideoPlanValidator()
        self.on_event = on_event or (lambda event, payload: None)

    def _emit(self, event: str, payload: Dict[str, Any]):
        self.on_event(event, payload)

    async def _process_single_scene(
        self,
        scene: SceneOutline,
        previous_context: str = "",
    ) -> MergedScene:
        """Execute parallel fan-out for a single scene across Speaker, Writer, and Visual agents."""
        self._emit("scene_start", {"scene_id": scene.scene_id, "title": scene.title})

        # Fan-out: run 3 workers concurrently with asyncio.gather
        speaker_task = self.speaker_agent.generate_narration(scene, previous_summary=previous_context)
        writer_task = self.writer_agent.generate_text_overlays(scene)
        visual_task = self.visual_agent.generate_visuals(scene)

        self._emit("fan_out_started", {"scene_id": scene.scene_id})
        
        speaker_out, writer_out, visual_out = await asyncio.gather(
            speaker_task, writer_task, visual_task
        )
        
        self._emit("fan_out_completed", {
            "scene_id": scene.scene_id,
            "narration_words": speaker_out.word_count,
            "text_elements_count": len(writer_out.text_elements),
            "visual_actions_count": len(visual_out.visual_actions),
        })

        # Merger step
        merged = self.merger_agent.merge_scene(
            outline=scene,
            speaker=speaker_out,
            writer=writer_out,
            visual=visual_out,
        )
        
        self._emit("scene_merged", {
            "scene_id": scene.scene_id,
            "actual_duration": merged.actual_duration_seconds,
            "adjustment_factor": merged.duration_adjustment_factor,
        })

        return merged

    async def run(
        self,
        topic: str,
        learning_goal: Optional[str] = None,
        target_audience: str = "Engineering Students",
    ) -> VideoManifest:
        """Run the end-to-end multi-agent pipeline."""
        self._emit("pipeline_started", {"topic": topic})

        # Step 1: Master Outline Agent generates curriculum
        self._emit("outline_started", {"topic": topic})
        scenes: List[SceneOutline] = await self.outline_agent.generate_curriculum(
            topic=topic,
            target_audience=target_audience,
        )
        self._emit("outline_completed", {"scene_count": len(scenes), "scenes": [s.model_dump() for s in scenes]})

        # Step 2: Process all scenes in parallel fan-out
        merged_scenes: List[MergedScene] = []
        previous_summary = ""

        for scene in scenes:
            merged = await self._process_single_scene(scene, previous_context=previous_summary)
            merged_scenes.append(merged)
            previous_summary = f"Scene {scene.scene_id}: {scene.title} - taught {scene.concept}"

        # Step 3: Master Plan Validation Engine (20-point audit)
        self._emit("validation_started", {"scene_count": len(merged_scenes)})
        validated_plan: FinalValidatedPlan = self.validator_agent.validate_and_compile(
            topic=topic,
            theme=self.theme,
            merged_scenes=merged_scenes,
        )
        self._emit("validation_completed", {
            "is_valid": validated_plan.validation.valid,
            "error_count": len(validated_plan.validation.errors),
            "warning_count": len(validated_plan.validation.warnings),
        })

        # Step 4: Assemble Master Video Manifest
        manifest = self.merger_agent.assemble_manifest(
            topic=topic,
            learning_goal=learning_goal or f"Mastering {topic}",
            merged_scenes=merged_scenes,
            metadata={"agent_pipeline_version": "1.0.0", "target_audience": target_audience},
        )
        manifest.validated_plan = validated_plan

        self._emit("pipeline_completed", {
            "total_scenes": len(manifest.scenes),
            "total_duration_seconds": manifest.total_duration_seconds,
            "is_valid": validated_plan.validation.valid,
        })

        return manifest
