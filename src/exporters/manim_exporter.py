"""
Manim Python script exporter converting VideoManifest into executable Manim CE animation scenes.
"""

from ..models.schemas import VideoManifest, MergedScene


class ManimExporter:
    """Exports a VideoManifest into clean Manim Community Edition Python code."""

    def export_to_code(self, manifest: VideoManifest) -> str:
        lines = [
            '"""',
            f'Generated Manim CE Digital Board Animation for: {manifest.topic}',
            f'Total scenes: {len(manifest.scenes)} | Total duration: {manifest.total_duration_seconds}s',
            '"""',
            '',
            'from manim import *',
            '',
            '# Configure render settings',
            'config.pixel_width = 1920',
            'config.pixel_height = 1080',
            'config.frame_rate = 60',
            'config.background_color = "#0B0F19"',
            '',
        ]

        for scene in manifest.scenes:
            scene_class_name = f"Scene_{scene.scene_id}"
            lines.append(f"class {scene_class_name}(Scene):")
            lines.append(f'    """Scene {scene.scene_id}: {scene.title}"""')
            lines.append("    def construct(self):")
            lines.append("        objects = {}")
            lines.append("")

            # 1. Visual Actions from Animation Director
            if scene.visual.visual_actions:
                lines.append("        # === DIGITAL BOARD VISUAL ACTIONS ===")
                for act in scene.visual.visual_actions:
                    obj_id = act.object_id
                    params = act.parameters
                    dur_str = act.duration.replace("s", "").strip()
                    try:
                        run_time = float(dur_str)
                    except ValueError:
                        run_time = 1.0

                    color = params.get("color", "WHITE")
                    if color == "primary":
                        color = 'BLUE_B'
                    elif color == "secondary":
                        color = 'GREEN_B'
                    elif color == "accent":
                        color = 'GOLD_B'
                    elif color == "warning":
                        color = 'RED_B'
                    elif color.startswith("#"):
                        color = f'"{color}"'

                    if act.action in ["CREATE_TEXT", "WRITE_TEXT"]:
                        text = params.get("text", params.get("label", obj_id)).replace('"', '\\"')
                        lines.append(f'        objects["{obj_id}"] = Text("{text}", font_size=28, color={color})')
                        pos = params.get("position", "center")
                        if "top" in pos:
                            lines.append(f'        objects["{obj_id}"].to_edge(UP, buff=1.0)')
                        elif "bottom" in pos:
                            lines.append(f'        objects["{obj_id}"].to_edge(DOWN, buff=1.0)')
                        else:
                            lines.append(f'        objects["{obj_id}"].move_to(ORIGIN)')
                        
                        if act.action == "WRITE_TEXT":
                            lines.append(f'        self.play(Write(objects["{obj_id}"]), run_time={run_time})')
                        else:
                            lines.append(f'        self.play(FadeIn(objects["{obj_id}"]), run_time={run_time})')

                    elif act.action in ["CREATE_RECTANGLE", "CREATE_DIAGRAM"]:
                        label = params.get("label", obj_id).replace('"', '\\"')
                        w = params.get("width", 3.0)
                        h = params.get("height", 1.4)
                        lines.append(f'        box_{obj_id} = RoundedRectangle(corner_radius=0.15, width={w}, height={h}, color={color})')
                        lines.append(f'        lbl_{obj_id} = Text("{label}", font_size=18, color=WHITE)')
                        lines.append(f'        objects["{obj_id}"] = VGroup(box_{obj_id}, lbl_{obj_id})')
                        
                        pos = params.get("position", "center")
                        if "top" in pos:
                            lines.append(f'        objects["{obj_id}"].to_edge(UP, buff=1.8)')
                        elif "left" in pos:
                            lines.append(f'        objects["{obj_id}"].to_edge(LEFT, buff=1.5)')
                        elif "right" in pos:
                            lines.append(f'        objects["{obj_id}"].to_edge(RIGHT, buff=1.5)')
                        elif "bottom" in pos:
                            lines.append(f'        objects["{obj_id}"].to_edge(DOWN, buff=1.5)')
                        else:
                            lines.append(f'        objects["{obj_id}"].move_to(ORIGIN)')
                            
                        lines.append(f'        self.play(Create(objects["{obj_id}"]), run_time={run_time})')

                    elif act.action == "CREATE_ARROW":
                        src = params.get("source_id", "")
                        dst = params.get("destination_id", "")
                        if src and dst:
                            lines.append(f'        if "{src}" in objects and "{dst}" in objects:')
                            lines.append(f'            objects["{obj_id}"] = Arrow(objects["{src}"].get_bottom(), objects["{dst}"].get_top(), buff=0.2, color={color})')
                            lines.append(f'            self.play(GrowArrow(objects["{obj_id}"]), run_time={run_time})')

                    elif act.action == "HIGHLIGHT":
                        lines.append(f'        if "{obj_id}" in objects:')
                        lines.append(f'            self.play(Indicate(objects["{obj_id}"], scale_factor=1.12), run_time={run_time})')

                    elif act.action == "TRANSFORM":
                        new_text = params.get("new_text", params.get("new_label", ""))
                        if new_text:
                            lines.append(f'        if "{obj_id}" in objects:')
                            lines.append(f'            new_mob = Text("{new_text}", font_size=28, color={color}).move_to(objects["{obj_id}"])')
                            lines.append(f'            self.play(ReplacementTransform(objects["{obj_id}"], new_mob), run_time={run_time})')
                            lines.append(f'            objects["{obj_id}"] = new_mob')

                    elif act.action == "REMOVE":
                        lines.append(f'        if "{obj_id}" in objects:')
                        lines.append(f'            self.play(FadeOut(objects["{obj_id}"]), run_time={run_time})')
                        lines.append(f'            del objects["{obj_id}"]')

                    elif act.action == "DRAW_PATH":
                        lines.append(f'        # Draw hand-drawn explanatory path')
                        lines.append(f'        path_{obj_id} = Line(LEFT*3, RIGHT*3, color={color})')
                        lines.append(f'        self.play(Create(path_{obj_id}), run_time={run_time})')

                    elif act.action == "WAIT":
                        lines.append(f'        self.wait({run_time})')
                    
                    lines.append("")

            # Narration hold sync
            lines.append(f"        # Narration audio buffer hold ({scene.actual_duration_seconds}s)")
            wait_time = max(scene.actual_duration_seconds - 6.0, 1.0)
            lines.append(f"        self.wait({wait_time:.1f})")
            lines.append("        self.play(*[FadeOut(mob) for mob in self.mobjects])")
            lines.append("")
            lines.append("")

        return "\n".join(lines)
