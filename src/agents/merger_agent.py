"""
Merger Agent: Multimodal Synchronization & Temporal Alignment Engine.
"""

from typing import List, Dict, Any
from ..models.schemas import (
    SceneOutline,
    SpeakerOutput,
    WriterOutput,
    VisualOutput,
    SynchronizedLayer,
    MergedScene,
    VideoManifest,
)


class MergerAgent:
    """Reconciles timing budgets and aligns audio, typography, and animation into a unified production timeline."""

    def merge_scene(
        self,
        outline: SceneOutline,
        speaker: SpeakerOutput,
        writer: WriterOutput,
        visual: VisualOutput,
    ) -> MergedScene:
        """Merge parallel worker outputs for a single scene and reconcile temporal constraints."""
        target_dur = outline.estimated_duration_seconds
        audio_dur = speaker.audio_duration_seconds or target_dur
        
        # Determine actual scene duration (audio is primary anchor)
        actual_dur = max(audio_dur, 5.0)
        
        # Calculate scaling adjustment factor if animation timeline needs stretching/compressing
        last_anim_end = 0.0
        for anim in visual.animations:
            anim_end = anim.start_time_seconds + anim.duration_seconds
            if anim_end > last_anim_end:
                last_anim_end = anim_end
                
        scale_factor = (actual_dur / last_anim_end) if last_anim_end > 0 else 1.0
        
        # Build synchronized timeline layers
        sync_layers: List[SynchronizedLayer] = []
        
        # 1. Break narration into sentence/phrase chunks
        sentences = [s.strip() for s in speaker.narration.replace("—", ". ").split(".") if s.strip()]
        if not sentences:
            sentences = [speaker.narration]
            
        time_per_sentence = actual_dur / max(len(sentences), 1)
        
        for idx, sentence in enumerate(sentences):
            start_t = round(idx * time_per_sentence, 2)
            end_t = round((idx + 1) * time_per_sentence, 2)
            
            # Associate visual animation if within window
            matching_anim_id = None
            if idx < len(visual.animations):
                matching_anim_id = visual.animations[idx].animation_id
                
            # Associate visual text element if within window
            matching_text = None
            matching_action = None
            if idx < len(writer.text_elements):
                elem = writer.text_elements[idx]
                matching_text = elem.text
                matching_action = elem.action
            elif writer.text_elements:
                elem = writer.text_elements[0]
                matching_text = elem.text
                matching_action = elem.action
                
            sync_layers.append(
                SynchronizedLayer(
                    timestamp_start=start_t,
                    timestamp_end=end_t,
                    spoken_phrase=sentence,
                    visual_animation_id=matching_anim_id,
                    text_overlay=matching_text,
                    text_action=matching_action,
                )
            )

        return MergedScene(
            scene_id=outline.scene_id,
            title=outline.title,
            target_duration_seconds=target_dur,
            actual_duration_seconds=actual_dur,
            duration_adjustment_factor=round(scale_factor, 2),
            speaker=speaker,
            writer=writer,
            visual=visual,
            sync_layers=sync_layers,
        )

    def assemble_manifest(
        self,
        topic: str,
        learning_goal: str,
        merged_scenes: List[MergedScene],
        metadata: Dict[str, Any] = None,
    ) -> VideoManifest:
        """Assembles the final production VideoManifest across all scenes."""
        total_duration = sum(s.actual_duration_seconds for s in merged_scenes)
        return VideoManifest(
            topic=topic,
            learning_goal=learning_goal,
            total_duration_seconds=round(total_duration, 2),
            scenes=merged_scenes,
            metadata=metadata or {},
        )
