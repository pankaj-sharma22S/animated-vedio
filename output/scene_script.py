"""
Generated Manim CE Digital Board Animation for: generate vedio of full working of transformer in ai
Total scenes: 3 | Total duration: 94.22s
"""

from manim import *

# Configure render settings
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_rate = 60
config.background_color = "#0B0F19"

class Scene_S1(Scene):
    """Scene S1: The Monolithic Bottleneck in Multimodal Video"""
    def construct(self):
        objects = {}

        # === DIGITAL BOARD VISUAL ACTIONS ===
        objects["txt_title"] = Text("The Monolithic Bottleneck", font_size=28, color=BLUE_B)
        objects["txt_title"].to_edge(UP, buff=1.0)
        self.play(Write(objects["txt_title"]), run_time=1.5)

        box_box_mono = RoundedRectangle(corner_radius=0.15, width=5.0, height=2.5, color=BLUE_B)
        lbl_box_mono = Text("Single Monolithic Model", font_size=18, color=WHITE)
        objects["box_mono"] = VGroup(box_box_mono, lbl_box_mono)
        objects["box_mono"].move_to(ORIGIN)
        self.play(Create(objects["box_mono"]), run_time=1.0)

        # Draw hand-drawn explanatory path
        path_path_tasks = Line(LEFT*3, RIGHT*3, color=subtext)
        self.play(Create(path_path_tasks), run_time=2.0)

        if "box_mono" in objects:
            self.play(Indicate(objects["box_mono"], scale_factor=1.12), run_time=1.5)

        objects["txt_fail_label"] = Text("Context Drift & Desync", font_size=28, color=RED_B)
        objects["txt_fail_label"].to_edge(DOWN, buff=1.0)
        self.play(Write(objects["txt_fail_label"]), run_time=1.2)

        # Narration audio buffer hold (34.22s)
        self.wait(28.2)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


class Scene_S2(Scene):
    """Scene S2: Hierarchical Multi-Agent Decomposition"""
    def construct(self):
        objects = {}

        # === DIGITAL BOARD VISUAL ACTIONS ===
        if "txt_title" in objects:
            new_mob = Text("Hierarchical Multi-Agent Architecture", font_size=28, color=BLUE_B).move_to(objects["txt_title"])
            self.play(ReplacementTransform(objects["txt_title"], new_mob), run_time=1.0)
            objects["txt_title"] = new_mob

        box_node_outline = RoundedRectangle(corner_radius=0.15, width=3.8, height=1.4, color=BLUE_B)
        lbl_node_outline = Text("Outline Dispatcher", font_size=18, color=WHITE)
        objects["node_outline"] = VGroup(box_node_outline, lbl_node_outline)
        objects["node_outline"].to_edge(UP, buff=1.8)
        self.play(Create(objects["node_outline"]), run_time=1.2)

        box_node_speaker = RoundedRectangle(corner_radius=0.15, width=2.8, height=1.4, color=GREEN_B)
        lbl_node_speaker = Text("Speaker Agent", font_size=18, color=WHITE)
        objects["node_speaker"] = VGroup(box_node_speaker, lbl_node_speaker)
        objects["node_speaker"].to_edge(LEFT, buff=1.5)
        self.play(Create(objects["node_speaker"]), run_time=0.8)

        box_node_writer = RoundedRectangle(corner_radius=0.15, width=2.8, height=1.4, color=GOLD_B)
        lbl_node_writer = Text("Writer Agent", font_size=18, color=WHITE)
        objects["node_writer"] = VGroup(box_node_writer, lbl_node_writer)
        objects["node_writer"].move_to(ORIGIN)
        self.play(Create(objects["node_writer"]), run_time=0.8)

        box_node_visual = RoundedRectangle(corner_radius=0.15, width=2.8, height=1.4, color="#EC4899")
        lbl_node_visual = Text("Visual Agent", font_size=18, color=WHITE)
        objects["node_visual"] = VGroup(box_node_visual, lbl_node_visual)
        objects["node_visual"].to_edge(RIGHT, buff=1.5)
        self.play(Create(objects["node_visual"]), run_time=0.8)

        if "node_outline" in objects and "node_speaker" in objects:
            objects["arr_out_to_speaker"] = Arrow(objects["node_outline"].get_bottom(), objects["node_speaker"].get_top(), buff=0.2, color=subtext)
            self.play(GrowArrow(objects["arr_out_to_speaker"]), run_time=0.6)

        if "node_outline" in objects and "node_writer" in objects:
            objects["arr_out_to_writer"] = Arrow(objects["node_outline"].get_bottom(), objects["node_writer"].get_top(), buff=0.2, color=subtext)
            self.play(GrowArrow(objects["arr_out_to_writer"]), run_time=0.6)

        if "node_outline" in objects and "node_visual" in objects:
            objects["arr_out_to_visual"] = Arrow(objects["node_outline"].get_bottom(), objects["node_visual"].get_top(), buff=0.2, color=subtext)
            self.play(GrowArrow(objects["arr_out_to_visual"]), run_time=0.6)

        # Narration audio buffer hold (31.11s)
        self.wait(25.1)
        self.play(*[FadeOut(mob) for mob in self.mobjects])


class Scene_S3(Scene):
    """Scene S3: Parallel Worker Execution & Temporal Merge"""
    def construct(self):
        objects = {}

        # === DIGITAL BOARD VISUAL ACTIONS ===
        if "txt_title" in objects:
            new_mob = Text("Temporal Synchronization & Merging", font_size=28, color=BLUE_B).move_to(objects["txt_title"])
            self.play(ReplacementTransform(objects["txt_title"], new_mob), run_time=1.0)
            objects["txt_title"] = new_mob

        box_node_merger = RoundedRectangle(corner_radius=0.15, width=5.0, height=1.6, color="#8B5CF6")
        lbl_node_merger = Text("Merger Agent (Sync Engine)", font_size=18, color=WHITE)
        objects["node_merger"] = VGroup(box_node_merger, lbl_node_merger)
        objects["node_merger"].to_edge(DOWN, buff=1.5)
        self.play(Create(objects["node_merger"]), run_time=1.0)

        if "node_speaker" in objects and "node_merger" in objects:
            objects["arr_speaker_to_merge"] = Arrow(objects["node_speaker"].get_bottom(), objects["node_merger"].get_top(), buff=0.2, color=GREEN_B)
            self.play(GrowArrow(objects["arr_speaker_to_merge"]), run_time=0.6)

        if "node_writer" in objects and "node_merger" in objects:
            objects["arr_writer_to_merge"] = Arrow(objects["node_writer"].get_bottom(), objects["node_merger"].get_top(), buff=0.2, color=GOLD_B)
            self.play(GrowArrow(objects["arr_writer_to_merge"]), run_time=0.6)

        if "node_visual" in objects and "node_merger" in objects:
            objects["arr_visual_to_merge"] = Arrow(objects["node_visual"].get_bottom(), objects["node_merger"].get_top(), buff=0.2, color="#EC4899")
            self.play(GrowArrow(objects["arr_visual_to_merge"]), run_time=0.6)

        if "node_merger" in objects:
            self.play(Indicate(objects["node_merger"], scale_factor=1.12), run_time=1.5)

        # Narration audio buffer hold (28.89s)
        self.wait(22.9)
        self.play(*[FadeOut(mob) for mob in self.mobjects])

