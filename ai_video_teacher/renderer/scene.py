"""
Continuous Single-Scene Manim Video Renderer with Strict Scene Isolation.
Guarantees clean transitions and eliminates element stacking between scenes.
"""

from pathlib import Path
from typing import Optional
from manim import Scene, config
from .executor import AnimationExecutor
from .themes import get_theme
from ..schemas.video import ValidatedVideoPlan


class ContinuousTeachingScene(Scene):
    """One single uninterrupted Manim Scene executing all scenes with strict isolation."""

    def __init__(self, plan: Optional[ValidatedVideoPlan] = None, **kwargs):
        super().__init__(**kwargs)
        self.plan = plan

    def construct(self):
        if not self.plan or not self.plan.scenes:
            return

        theme = get_theme(self.plan.theme)
        self.camera.background_color = theme["background"]
        executor = AnimationExecutor(self, theme_name=self.plan.theme)

        total_scenes = len(self.plan.scenes)

        for idx, scene in enumerate(self.plan.scenes):
            # Step 1: Initialize fresh isolated SceneContext (State Isolation)
            executor.start_new_scene(scene.scene_id)

            scene_action_time = 0.0

            # Step 2: Render Top Header (Title + Intuition)
            first_sentence = scene.narration.split(".")[0] + "." if "." in scene.narration else scene.narration[:60]
            header_title = f"{scene.scene_id}: {scene.narration[:24]}..." if len(scene.narration) > 24 else scene.scene_id
            executor.render_scene_header(title=header_title, intuition=first_sentence)
            scene_action_time += 1.0

            # Step 3: Execute Visual Actions (Main Stage)
            for act in scene.visual_actions:
                executor.execute_visual_action(act)
                dur_str = str(act.duration).replace("s", "").strip()
                try:
                    scene_action_time += float(dur_str)
                except ValueError:
                    scene_action_time += 0.8

            # Step 4: Execute Typography Text Actions (Footer Zone)
            for text_act in scene.text_actions:
                executor.execute_text_action(text_act)
                scene_action_time += 0.6

            # Step 5: Hold for exact speech audio duration
            remaining_audio_time = max(scene.duration - scene_action_time, 0.6)
            self.wait(remaining_audio_time)

            # Step 6: Strict Scene Cleanup (Disposes all scene mobjects before next scene starts)
            if idx < total_scenes - 1:
                executor.cleanup_current_scene(run_time=0.4)
                self.wait(0.1)

        # Final hold at end of video
        self.wait(1.0)


def render_manim_video(
    plan: ValidatedVideoPlan,
    output_dir: str = "outputs",
    filename: str = "manim_raw.mp4",
) -> Path:
    """Renders the continuous Manim video scene and returns the generated MP4 path."""
    out_path = Path(output_dir).resolve()
    out_path.mkdir(parents=True, exist_ok=True)
    raw_video_path = out_path / filename

    # Configure Manim settings for fast, crisp 720p 30fps render
    config.pixel_width = 1280
    config.pixel_height = 720
    config.frame_rate = 30
    config.media_dir = str(out_path / "manim_temp")
    config.video_dir = str(out_path)
    config.output_file = filename
    config.verbosity = "WARNING"
    config.disable_caching = True

    scene = ContinuousTeachingScene(plan=plan)
    scene.render()

    if raw_video_path.exists():
        return raw_video_path

    for found_mp4 in out_path.rglob("*.mp4"):
        if filename in found_mp4.name or "ContinuousTeachingScene" in found_mp4.name:
            return found_mp4

    return raw_video_path
