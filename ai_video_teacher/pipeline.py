"""
Core End-to-End Video Generation Pipeline.
Executes Topic Analyzer -> Parallel Agents -> Validator -> Local Voice TTS -> Manim Renderer -> FFmpeg.
"""

import asyncio
from pathlib import Path
from typing import Optional, Callable, Dict, Any

from .ollama_client import OllamaClient
from .schemas.video import TopicPlan, SpeakerScene, WriterScene, VisualScene, ValidatedVideoPlan
from .agents.topic import TopicAnalyzer
from .agents.speaker import SpeakerAgent
from .agents.writer import WriterAgent
from .agents.visual import VisualAgent
from .agents.validator import VideoPlanValidator
from .audio.piper import LocalTTSEngine
from .renderer.scene import render_manim_video
from .video.ffmpeg import VideoAudioCompositor


class VideoTeacherPipeline:
    """End-to-end automated teaching video generation pipeline."""

    def __init__(
        self,
        ollama_host: str = "http://localhost:11434",
        output_dir: str = "outputs",
        on_progress: Optional[Callable[[str, float], None]] = None,
    ):
        self.output_dir = Path(output_dir).resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.client = OllamaClient(host=ollama_host)
        self.topic_analyzer = TopicAnalyzer(self.client)
        self.speaker_agent = SpeakerAgent(self.client)
        self.writer_agent = WriterAgent(self.client)
        self.visual_agent = VisualAgent(self.client)
        self.validator = VideoPlanValidator()
        self.tts = LocalTTSEngine(str(self.output_dir))
        self.compositor = VideoAudioCompositor()
        self.on_progress = on_progress or (lambda msg, pct: None)

    def _progress(self, message: str, percent: float):
        self.on_progress(message, percent)

    async def generate_video(self, topic: str, theme: str = "dark") -> Path:
        """Main entry point: takes a topic and returns path to a real playable MP4 video."""
        clean_topic = topic.strip()
        
        # Step 1: Analyze topic & create lesson curriculum
        self._progress("Analyzing topic & planning lesson...", 0.15)
        topic_plan: TopicPlan = await self.topic_analyzer.analyze(clean_topic)

        # Step 2: Parallel fan-out execution across Speaker, Writer, and Visual agents
        self._progress("Creating narration, typography, and visual animation plan...", 0.35)
        speaker_tasks = [self.speaker_agent.generate(scene) for scene in topic_plan.scenes]
        writer_tasks = [self.writer_agent.generate(scene) for scene in topic_plan.scenes]
        visual_tasks = [self.visual_agent.generate(scene) for scene in topic_plan.scenes]

        all_results = await asyncio.gather(
            asyncio.gather(*speaker_tasks),
            asyncio.gather(*writer_tasks),
            asyncio.gather(*visual_tasks),
        )
        speakers: list[SpeakerScene] = all_results[0]
        writers: list[WriterScene] = all_results[1]
        visuals: list[VisualScene] = all_results[2]

        # Step 3: Validate & auto-repair plan
        self._progress("Auditing and repairing 20-point digital board consistency...", 0.50)
        validated_plan: ValidatedVideoPlan = self.validator.validate_and_repair(
            topic_plan=topic_plan,
            speakers=speakers,
            writers=writers,
            visuals=visuals,
        )
        validated_plan.theme = theme

        # Step 4: Synthesize voiceover & measure audio durations
        self._progress("Generating voiceover audio & measuring exact durations...", 0.65)
        master_audio_path, updated_scenes = self.tts.synthesize_all(validated_plan.scenes)
        validated_plan.scenes = updated_scenes

        # Step 5: Render continuous Manim animation scene
        self._progress("Rendering continuous digital board whiteboard animation...", 0.80)
        raw_video_path = render_manim_video(
            plan=validated_plan,
            output_dir=str(self.output_dir),
            filename="manim_raw.mp4",
        )

        # Step 6: Combine Manim video + Voice audio via FFmpeg
        self._progress("Compositing final synchronized MP4 video...", 0.95)
        safe_topic_slug = "".join(c if c.isalnum() else "_" for c in clean_topic[:30]).lower()
        final_mp4_path = self.output_dir / f"teaching_video_{safe_topic_slug}.mp4"

        final_output = self.compositor.combine(
            video_path=raw_video_path,
            audio_path=master_audio_path,
            output_path=final_mp4_path,
        )

        self._progress("Video ready!", 1.0)
        return final_output
