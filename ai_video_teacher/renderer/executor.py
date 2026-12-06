"""
Deterministic Animation Executor with 3D Themes & Strict Slot Overwrite Prevention.
Guarantees: If text exists in a spatial slot, it is removed BEFORE new text is written.
"""

from typing import Dict, Any, List, Optional
from manim import (
    Scene,
    Write,
    FadeIn,
    FadeOut,
    Create,
    GrowArrow,
    Indicate,
    ReplacementTransform,
    VGroup,
    Dot,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    ORIGIN,
    np,
)

from .objects import (
    create_3d_board_node,
    create_3d_database_cylinder,
    create_3d_neural_prism,
    create_3d_token_sequence,
    create_3d_vector_space_diagram,
    create_3d_funnel_retrieval_diagram,
    create_3d_api_gateway_diagram,
    create_3d_chunking_diagram,
    create_3d_bipartite_network,
    create_3d_attention_matrix,
    create_3d_summary_view,
    create_board_text,
    create_header_group,
    create_board_arrow,
    create_data_packet,
)
from .layout import BoardLayout
from .themes import get_theme
from ..schemas.video import VisualAction, TextAction


class SceneContext:
    """Isolated state container for a single scene with spatial slot tracking."""

    def __init__(self, scene_id: str, version: int):
        self.scene_id = scene_id
        self.version = version
        self.objects: Dict[str, Any] = {}
        self.slot_occupants: Dict[str, str] = {}  # slot_name -> object_id
        self.all_mobjects: List[Any] = []

    def register(self, obj_id: str, mobject: Any, slot: str = "custom"):
        self.objects[obj_id] = mobject
        self.slot_occupants[slot] = obj_id
        if mobject not in self.all_mobjects:
            self.all_mobjects.append(mobject)

    def unregister(self, obj_id: str):
        if obj_id in self.objects:
            del self.objects[obj_id]
        slots_to_clear = [s for s, oid in self.slot_occupants.items() if oid == obj_id]
        for s in slots_to_clear:
            del self.slot_occupants[s]


class AnimationExecutor:
    """Executes visual and text actions on a live Manim Scene with strict lifecycle cleanup."""

    def __init__(self, scene: Scene, theme_name: str = "dark"):
        self.scene = scene
        self.theme = get_theme(theme_name)
        self.current_context: Optional[SceneContext] = None
        self.scene_version: int = 0

    def resolve_color(self, color_name: Any) -> str:
        if isinstance(color_name, (list, tuple)):
            c_str = str(color_name[0]) if color_name else "primary"
        else:
            c_str = str(color_name) if color_name is not None else "primary"

        c_low = c_str.lower().strip()
        if c_low in self.theme:
            return self.theme[c_low]
        elif c_str.startswith("#"):
            return c_str

        if "blue" in c_low or "data" in c_low or "info" in c_low:
            return self.theme["blue"]
        elif "purp" in c_low or "model" in c_low or "trans" in c_low:
            return self.theme["purple"]
        elif "green" in c_low or "succ" in c_low or "out" in c_low:
            return self.theme["green"]
        elif "yell" in c_low or "gold" in c_low or "acc" in c_low:
            return self.theme["yellow"]
        elif "red" in c_low or "warn" in c_low or "err" in c_low:
            return self.theme["red"]

        return self.theme["primary"]

    def start_new_scene(self, scene_id: str) -> SceneContext:
        """Initializes a clean, isolated SceneContext."""
        self.scene_version += 1
        self.current_context = SceneContext(scene_id, self.scene_version)
        return self.current_context

    def cleanup_current_scene(self, run_time: float = 0.5):
        """Cleans up all visual elements belonging to the active scene, leaving canvas 100% pristine."""
        if not self.current_context or not self.current_context.all_mobjects:
            return

        mobjects_to_remove = list(self.current_context.all_mobjects)
        if mobjects_to_remove:
            self.scene.play(*[FadeOut(m, shift=DOWN * 0.2) for m in mobjects_to_remove], run_time=run_time)

        self.current_context.objects.clear()
        self.current_context.slot_occupants.clear()
        self.current_context.all_mobjects.clear()

    def render_scene_header(self, title: str, intuition: str):
        """Renders the top Header zone (Title + Intuition) with strict slot clearing."""
        if not self.current_context:
            return

        # Check if header slot is occupied, remove first if so
        if "header_slot" in self.current_context.slot_occupants:
            old_id = self.current_context.slot_occupants["header_slot"]
            if old_id in self.current_context.objects:
                self.scene.play(FadeOut(self.current_context.objects[old_id]), run_time=0.25)
                self.current_context.unregister(old_id)

        header_group = create_header_group(
            title=title,
            intuition=intuition,
            title_color=self.theme["purple"],
            intuition_color=self.theme["text"],
        )
        header_group.move_to(np.array([0.0, BoardLayout.HEADER_Y, 0.0]))
        
        self.current_context.register("scene_header", header_group, slot="header_slot")
        self.scene.play(Write(header_group), run_time=1.0)

    def execute_visual_action(self, action: VisualAction):
        """Executes high-level visual action commands."""
        if not self.current_context:
            return

        act_type = str(action.action)
        obj_id = str(action.object_id) if action.object_id else f"obj_{action.step}"
        params = action.parameters or {}
        pos_raw = params.get("position", "visual_center")
        slot_name = f"slot_{str(pos_raw)}"

        dur_str = str(action.duration).replace("s", "").strip()
        try:
            run_time = float(dur_str)
        except ValueError:
            run_time = 1.0
        run_time = max(run_time, 0.3)

        # 1. High-Level 3D Diagram Dispatcher
        if act_type == "CREATE_DIAGRAM":
            raw_diag_type = params.get("type", "pipeline")
            diag_type = str(raw_diag_type).lower() if raw_diag_type is not None else "pipeline"

            if "vector" in diag_type or "space" in diag_type:
                mob = create_3d_vector_space_diagram(params.get("points"))
            elif "funnel" in diag_type or "retriev" in diag_type:
                mob = create_3d_funnel_retrieval_diagram()
            elif "chunk" in diag_type or "slid" in diag_type:
                mob = create_3d_chunking_diagram()
            elif "api" in diag_type or "gate" in diag_type or "micro" in diag_type:
                mob = create_3d_api_gateway_diagram()
            elif "neural" in diag_type or "layer" in diag_type or "prism" in diag_type:
                mob = create_3d_neural_prism()
            elif "token" in diag_type:
                mob = create_3d_token_sequence(params.get("tokens"))
            elif "matrix" in diag_type or "heat" in diag_type:
                mob = create_3d_attention_matrix()
            elif "network" in diag_type or "bipart" in diag_type:
                mob = create_3d_bipartite_network()
            elif "summary" in diag_type:
                mob = create_3d_summary_view(params.get("items"))
            else:
                raw_label = params.get("label") or params.get("text") or obj_id
                label = " ".join(str(x) for x in raw_label) if isinstance(raw_label, (list, tuple)) else str(raw_label)
                mob = create_3d_board_node(label, width=3.4, height=1.3, color_hex=self.theme["primary"])

            # Slot check: clear existing visual in center stage first if needed
            if "stage_slot" in self.current_context.slot_occupants:
                old_id = self.current_context.slot_occupants["stage_slot"]
                if old_id in self.current_context.objects:
                    self.scene.play(FadeOut(self.current_context.objects[old_id]), run_time=0.3)
                    self.current_context.unregister(old_id)

            mob.move_to(self._resolve_position(pos_raw, params))
            self.current_context.register(obj_id, mob, slot="stage_slot")
            self.scene.play(Create(mob), run_time=run_time)

        # 2. Kinetic Text & Titles (STRICT REMOVE-FIRST THEN WRITE RULE)
        elif act_type in ["CREATE_TEXT", "WRITE_TEXT"]:
            raw_text = params.get("text") or params.get("label") or obj_id
            text_str = " ".join(str(x) for x in raw_text) if isinstance(raw_text, (list, tuple)) else str(raw_text)

            raw_font_role = params.get("font_role", params.get("style", "label"))
            font_role = str(raw_font_role) if raw_font_role is not None else "label"

            color_role = params.get("color_role", params.get("color", "text"))
            color_hex = self.resolve_color(color_role)
            font_size = 20 if font_role in ["title", "section"] else 16

            # STEP 1: REMOVE PREVIOUS TEXT IN THIS SLOT/ID FIRST
            if obj_id in self.current_context.objects:
                old_mob = self.current_context.objects[obj_id]
                self.scene.play(FadeOut(old_mob), run_time=0.25)
                self.current_context.unregister(obj_id)

            if slot_name in self.current_context.slot_occupants:
                old_id = self.current_context.slot_occupants[slot_name]
                if old_id in self.current_context.objects:
                    self.scene.play(FadeOut(self.current_context.objects[old_id]), run_time=0.25)
                    self.current_context.unregister(old_id)

            # STEP 2: WRITE THE NEW TEXT IN THE CLEAN SLOT
            mob = create_board_text(text_str, font_size=font_size, color_hex=color_hex, font_role=font_role)
            mob.move_to(self._resolve_position(pos_raw, params))
            self.current_context.register(obj_id, mob, slot=slot_name)

            if act_type == "WRITE_TEXT":
                self.scene.play(Write(mob), run_time=run_time)
            else:
                self.scene.play(FadeIn(mob, shift=UP * 0.15), run_time=run_time)

        # 3. 3D Architectural Node
        elif act_type in ["CREATE_RECTANGLE", "CREATE_NODE"]:
            raw_label = params.get("label") or params.get("text") or obj_id
            label = " ".join(str(x) for x in raw_label) if isinstance(raw_label, (list, tuple)) else str(raw_label)

            color_hex = self.resolve_color(params.get("color_role", params.get("color", "primary")))
            fill_hex = self.theme.get("node_fill", "#111827")
            w = float(params.get("width", 3.2))
            h = float(params.get("height", 1.3))

            mob = create_3d_board_node(label, width=w, height=h, color_hex=color_hex, fill_hex=fill_hex)
            mob.move_to(self._resolve_position(pos_raw, params))
            self.current_context.register(obj_id, mob, slot=slot_name)
            self.scene.play(Create(mob), run_time=run_time)

        # 4. 3D Database Cylinder
        elif "DATABASE" in act_type or "CYLINDER" in act_type:
            raw_label = params.get("label") or "DB Vector"
            label = " ".join(str(x) for x in raw_label) if isinstance(raw_label, (list, tuple)) else str(raw_label)
            color_hex = self.resolve_color(params.get("color_role", "yellow"))
            mob = create_3d_database_cylinder(label=label, color_hex=color_hex)
            mob.move_to(self._resolve_position(pos_raw, params))
            self.current_context.register(obj_id, mob, slot=slot_name)
            self.scene.play(Create(mob), run_time=run_time)

        # 5. Arrows & Connections
        elif act_type == "CREATE_ARROW":
            src_id = str(params.get("source_id", ""))
            dst_id = str(params.get("destination_id", ""))
            color_hex = self.resolve_color(params.get("color_role", params.get("color", "subtext")))
            if src_id in self.current_context.objects and dst_id in self.current_context.objects:
                arrow = create_board_arrow(
                    self.current_context.objects[src_id],
                    self.current_context.objects[dst_id],
                    color_hex=color_hex,
                )
                self.current_context.register(obj_id, arrow, slot=f"arrow_{obj_id}")
                self.scene.play(GrowArrow(arrow), run_time=run_time)

        # 6. Data Flow Pulse (Streaming moving packet)
        elif act_type == "DATA_FLOW":
            src_id = str(params.get("source_id", ""))
            dst_id = str(params.get("destination_id", ""))
            color_hex = self.resolve_color(params.get("color_role", params.get("color", "blue")))
            if src_id in self.current_context.objects and dst_id in self.current_context.objects:
                start_pt = self.current_context.objects[src_id].get_center()
                end_pt = self.current_context.objects[dst_id].get_center()
                packet = create_data_packet(color_hex=color_hex)
                packet.move_to(start_pt)
                self.scene.play(FadeIn(packet, scale=0.5), run_time=0.2)
                self.scene.play(packet.animate.move_to(end_pt), run_time=max(run_time - 0.4, 0.4))
                self.scene.play(FadeOut(packet, scale=1.2), run_time=0.2)

        # 7. Highlight & Pulse
        elif act_type in ["HIGHLIGHT", "PULSE"]:
            if obj_id in self.current_context.objects:
                self.scene.play(Indicate(self.current_context.objects[obj_id], scale_factor=1.12), run_time=run_time)

        # 8. State Transformation
        elif act_type == "TRANSFORM":
            raw_text = params.get("new_text") or params.get("text") or params.get("new_label")
            new_text = " ".join(str(x) for x in raw_text) if isinstance(raw_text, (list, tuple)) else (str(raw_text) if raw_text else None)

            color_hex = self.resolve_color(params.get("color_role", params.get("color", "primary")))
            if obj_id in self.current_context.objects and new_text:
                old_mob = self.current_context.objects[obj_id]
                new_mob = create_board_text(new_text, font_size=18, color_hex=color_hex).move_to(old_mob.get_center())
                self.scene.play(ReplacementTransform(old_mob, new_mob), run_time=run_time)
                new_id = str(params.get("new_object_id", obj_id))
                self.current_context.register(new_id, new_mob, slot=slot_name)
                if new_id != obj_id:
                    self.current_context.unregister(obj_id)

        # 9. Movement
        elif act_type == "MOVE":
            new_pos_raw = params.get("new_position") or params.get("position", "visual_center")
            if obj_id in self.current_context.objects:
                target_coords = self._resolve_position(new_pos_raw, params)
                self.scene.play(self.current_context.objects[obj_id].animate.move_to(target_coords), run_time=run_time)

        # 10. Explicit Removal
        elif act_type == "REMOVE":
            if obj_id in self.current_context.objects:
                self.scene.play(FadeOut(self.current_context.objects[obj_id]), run_time=run_time)
                self.current_context.unregister(obj_id)

        # 11. Wait
        elif act_type == "WAIT":
            self.scene.wait(run_time)

    def execute_text_action(self, text_act: TextAction):
        """Displays bottom takeaway or anchor label with strict slot clearing."""
        if not self.current_context:
            return

        slot_name = "footer_slot"
        # REMOVE PREVIOUS TEXT IN FOOTER SLOT FIRST
        if slot_name in self.current_context.slot_occupants:
            old_id = self.current_context.slot_occupants[slot_name]
            if old_id in self.current_context.objects:
                self.scene.play(FadeOut(self.current_context.objects[old_id]), run_time=0.25)
                self.current_context.unregister(old_id)

        obj_id = f"text_{text_act.id}"
        color_hex = self.theme["yellow"] if text_act.action == "HIGHLIGHT" else self.theme["subtext"]
        raw_text = text_act.text
        text_str = " ".join(str(x) for x in raw_text) if isinstance(raw_text, (list, tuple)) else str(raw_text)
        mob = create_board_text(text_str, font_size=15, color_hex=color_hex, font_role=text_act.font_role)
        mob.move_to(np.array([0.0, BoardLayout.FOOTER_Y, 0.0]))

        self.current_context.register(obj_id, mob, slot=slot_name)
        if text_act.action == "WRITE":
            self.scene.play(Write(mob), run_time=0.6)
        else:
            self.scene.play(FadeIn(mob, shift=UP * 0.1), run_time=0.5)

    def _resolve_position(self, pos_raw: Any, params: Dict[str, Any]):
        offset_x = float(params.get("offset_x", 0.0))
        offset_y = float(params.get("offset_y", 0.0))
        return BoardLayout.get_zone_coords(pos_raw, offset_x, offset_y)
