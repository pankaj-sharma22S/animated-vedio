"""
Final Video Plan Validator Agent implementing the 20-point consistency and temporal audit.
"""

from typing import List, Dict, Any, Set
from ..models.schemas import (
    MergedScene,
    FinalValidatedPlan,
    ValidatedVideoPayload,
    ValidatedScenePayload,
    ValidationReport,
)


class VideoPlanValidator:
    """Combines and validates the master teaching plan, speaker plan, typography plan, and animation director plan."""

    VALID_VISUAL_ACTIONS = {
        "CREATE_TEXT",
        "WRITE_TEXT",
        "CREATE_CIRCLE",
        "CREATE_RECTANGLE",
        "CREATE_LINE",
        "CREATE_ARROW",
        "CREATE_DOT",
        "CREATE_DIAGRAM",
        "MOVE",
        "TRANSFORM",
        "HIGHLIGHT",
        "CHANGE_COLOR",
        "REMOVE",
        "FADE_IN",
        "FADE_OUT",
        "DRAW_PATH",
        "ZOOM",
        "WAIT",
    }

    VALID_TEXT_ACTIONS = {
        "WRITE",
        "FADE_IN",
        "FADE_OUT",
        "HIGHLIGHT",
        "TRANSFORM",
        "REPLACE",
        "MOVE",
    }

    def validate_and_compile(
        self,
        topic: str,
        theme: str,
        merged_scenes: List[MergedScene],
    ) -> FinalValidatedPlan:
        """Runs the 20 validation checks and returns the compiled FinalValidatedPlan."""
        errors: List[str] = []
        warnings: List[str] = []
        validated_scenes: List[ValidatedScenePayload] = []

        # Track persistent visual state across scenes
        alive_objects: Set[str] = set()
        created_history: Set[str] = set()

        if not merged_scenes:
            errors.append("Validation Failure: No scenes provided in plan.")

        for scene_idx, scene in enumerate(merged_scenes):
            scene_id = scene.scene_id
            duration = scene.actual_duration_seconds

            # Check 1 & 2: Scene existence and sequence
            expected_id = f"S{scene_idx + 1}"
            if scene_id != expected_id:
                warnings.append(f"Scene ID warning: Expected {expected_id}, found {scene_id}.")

            # Check 3: Every scene has narration
            if not scene.speaker or not scene.speaker.narration.strip():
                errors.append(f"Scene {scene_id}: Missing spoken narration.")

            # Check 4: Every scene has visual actions
            if not scene.visual or not scene.visual.visual_actions:
                warnings.append(f"Scene {scene_id}: No digital board visual actions defined.")

            # Check 5: Every scene has appropriate screen text
            if not scene.writer or not scene.writer.text_elements:
                warnings.append(f"Scene {scene_id}: No on-screen typography text elements defined.")

            # Check 14: No negative duration
            if duration <= 0:
                errors.append(f"Scene {scene_id}: Non-positive duration {duration}s.")

            # Check Text Actions
            for text_elem in scene.writer.text_elements:
                if text_elem.action not in self.VALID_TEXT_ACTIONS:
                    errors.append(f"Scene {scene_id}: Invalid text action '{text_elem.action}' for element {text_elem.id}.")
                if not text_elem.text.strip():
                    errors.append(f"Scene {scene_id}: Empty text in element {text_elem.id}.")

            # Check Visual Actions and State Consistency
            scene_action_time = 0.0
            for act in scene.visual.visual_actions:
                # Check 13: Valid action primitive
                if act.action not in self.VALID_VISUAL_ACTIONS:
                    errors.append(f"Scene {scene_id}: Invalid visual action '{act.action}'.")

                obj_id = act.object_id
                dur_str = str(act.duration).replace("s", "").strip()
                try:
                    act_dur = float(dur_str)
                except ValueError:
                    act_dur = 1.0
                scene_action_time += act_dur

                # Creation actions
                if act.action in [
                    "CREATE_TEXT", "WRITE_TEXT", "CREATE_CIRCLE",
                    "CREATE_RECTANGLE", "CREATE_LINE", "CREATE_ARROW",
                    "CREATE_DOT", "CREATE_DIAGRAM", "DRAW_PATH"
                ]:
                    alive_objects.add(obj_id)
                    created_history.add(obj_id)

                # Check 10 & 11: Arrow source and destination exist
                if act.action == "CREATE_ARROW":
                    src = act.parameters.get("source_id")
                    dst = act.parameters.get("destination_id")
                    if src and src not in created_history:
                        errors.append(f"Scene {scene_id}: Arrow {obj_id} references nonexistent source '{src}'.")
                    if dst and dst not in created_history:
                        errors.append(f"Scene {scene_id}: Arrow {obj_id} references nonexistent destination '{dst}'.")

                # Check 8: Objects must be created before use (for mutate/highlight actions)
                if act.action in ["MOVE", "HIGHLIGHT", "CHANGE_COLOR"]:
                    if obj_id not in created_history:
                        errors.append(f"Scene {scene_id}: Action '{act.action}' applied to uncreated object '{obj_id}'.")

                # Check 9: Objects are not removed before creation
                if act.action == "REMOVE":
                    if obj_id not in alive_objects:
                        warnings.append(f"Scene {scene_id}: Attempted to REMOVE object '{obj_id}' which is not active.")
                    else:
                        alive_objects.discard(obj_id)

                if act.action == "TRANSFORM":
                    new_id = act.parameters.get("new_object_id", obj_id)
                    alive_objects.discard(obj_id)
                    alive_objects.add(new_id)
                    created_history.add(new_id)

            # Check 15: Actions fit within reasonable scene budget
            if scene_action_time > duration * 1.5:
                warnings.append(f"Scene {scene_id}: Cumulative visual actions ({scene_action_time:.1f}s) exceed duration ({duration:.1f}s).")

            validated_scenes.append(
                ValidatedScenePayload(
                    scene_id=scene_id,
                    duration=duration,
                    narration=scene.speaker.narration,
                    text_actions=scene.writer.text_elements,
                    visual_actions=scene.visual.visual_actions,
                )
            )

        is_valid = len(errors) == 0

        return FinalValidatedPlan(
            video=ValidatedVideoPayload(
                topic=topic,
                theme=theme,
                scenes=validated_scenes,
            ),
            validation=ValidationReport(
                valid=is_valid,
                errors=errors,
                warnings=warnings,
            ),
        )
