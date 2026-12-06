"""
Stunning 3D Isometric Architectural Primitives & Diagram Builders.
Provides isometric depth, 3D database cylinders, neural prisms, glassmorphic cards, and data flows.
"""

from typing import List, Tuple, Optional, Dict, Any
from manim import (
    VGroup,
    Text,
    MathTex,
    RoundedRectangle,
    Rectangle,
    Circle,
    Ellipse,
    Arrow,
    DoubleArrow,
    Line,
    DashedLine,
    Dot,
    Polygon,
    ORIGIN,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    np,
)
from .layout import BoardLayout


def create_board_text(
    text: str,
    font_size: int = 22,
    color_hex: str = "#FFFFFF",
    font_role: str = "label",
    max_chars: int = 44,
) -> Text:
    """Creates typography styled according to its semantic font role."""
    wrapped_text = BoardLayout.wrap_text(text, max_chars_per_line=max_chars)
    weight = "BOLD" if font_role in ["title", "keyword", "section"] else "NORMAL"
    return Text(wrapped_text, font_size=font_size, color=color_hex, weight=weight, line_spacing=1.15)


def create_header_group(
    title: str,
    intuition: str = "",
    title_color: str = "#A855F7",
    intuition_color: str = "#F8FAFC",
) -> VGroup:
    """Creates standard Header layout: Title + 1-2 line Conversational Intuition."""
    group = VGroup()
    if title:
        t_mob = Text(title.upper(), font_size=23, color=title_color, weight="BOLD")
        group.add(t_mob)

    if intuition:
        wrapped_intuition = BoardLayout.wrap_text(intuition, max_chars_per_line=48)
        i_mob = Text(wrapped_intuition, font_size=16, color=intuition_color, line_spacing=1.1)
        if len(group) > 0:
            i_mob.next_to(group[0], DOWN, buff=0.16)
        group.add(i_mob)

    return group


# 1. 3D ISOMETRIC GLASSMORPHIC CARD (Architecture Container)
def create_3d_board_node(
    label: str,
    width: float = 3.2,
    height: float = 1.3,
    color_hex: str = "#38BDF8",
    fill_hex: str = "#111827",
    font_size: int = 15,
) -> VGroup:
    """Creates a 3D isometric card with front face, extrusion shadow, and glowing rim."""
    offset = np.array([0.15, -0.15, 0])

    # 1. Deep back shadow
    back_shadow = RoundedRectangle(
        corner_radius=0.15,
        width=width,
        height=height,
        color="#030712",
        fill_color="#030712",
        fill_opacity=0.7,
        stroke_width=0,
    ).shift(offset * 1.5)

    # 2. 3D Extrusion Side Layer
    side_layer = RoundedRectangle(
        corner_radius=0.15,
        width=width,
        height=height,
        color="#1E293B",
        fill_color="#1E293B",
        fill_opacity=0.9,
        stroke_width=1.5,
    ).shift(offset)

    # 3. Front Glass Face with glowing neon rim
    front_face = RoundedRectangle(
        corner_radius=0.15,
        width=width,
        height=height,
        color=color_hex,
        fill_color=fill_hex,
        fill_opacity=0.85,
        stroke_width=2.5,
    )

    wrapped_label = BoardLayout.wrap_text(label, max_chars_per_line=18)
    txt = Text(wrapped_label, font_size=font_size, color="#FFFFFF", weight="BOLD")
    txt.move_to(front_face.get_center())

    return VGroup(back_shadow, side_layer, front_face, txt)


# 2. 3D DATABASE STORAGE CYLINDER
def create_3d_database_cylinder(
    label: str = "Vector DB",
    color_hex: str = "#F59E0B",
    fill_hex: str = "#111827",
    width: float = 2.4,
    height: float = 1.6,
) -> VGroup:
    """Creates a 3D layered database cylinder."""
    group = VGroup()
    body = RoundedRectangle(corner_radius=0.1, width=width, height=height, color=color_hex, fill_color=fill_hex, fill_opacity=0.85, stroke_width=2.2)
    top_cap = Ellipse(width=width, height=0.45, color=color_hex, fill_color=color_hex, fill_opacity=0.4, stroke_width=2.0).move_to(body.get_top())
    bot_cap = Ellipse(width=width, height=0.45, color=color_hex, fill_color=fill_hex, fill_opacity=0.85, stroke_width=2.0).move_to(body.get_bottom())
    mid_ring = Ellipse(width=width - 0.1, height=0.35, color=color_hex, fill_opacity=0.15, stroke_width=1.5).move_to(body.get_center())

    txt = Text(label, font_size=14, color="#FFFFFF", weight="BOLD").move_to(body.get_center())
    group.add(body, bot_cap, mid_ring, top_cap, txt)
    return group


# 3. 3D NEURAL PRISM & STACKED TRANSFORMER LAYERS
def create_3d_neural_prism(
    layers_count: int = 3,
    color_hex: str = "#A855F7",
) -> VGroup:
    """Creates stacked 3D isometric transformer layers."""
    group = VGroup()
    labels = ["Self-Attention", "Add & Norm", "Feed-Forward"]
    for i in range(layers_count):
        y_offset = (i - (layers_count - 1) / 2) * 0.75
        col = "#A855F7" if i % 2 == 0 else "#38BDF8"
        card = create_3d_board_node(labels[i % len(labels)], width=3.4, height=0.65, color_hex=col, font_size=12)
        card.shift(UP * y_offset)
        group.add(card)
    return group


# 4. 3D ISOMETRIC TOKEN CUBES
def create_3d_token_sequence(
    tokens: Optional[List[str]] = None,
    color_hex: str = "#10B981",
) -> VGroup:
    """Creates a row of 3D isometric token capsules."""
    tokens = tokens or ["<s>", "Query", "Tokens", "<eos>"]
    group = VGroup()
    for token in tokens:
        cube = create_3d_board_node(token, width=1.4, height=0.75, color_hex=color_hex, font_size=13)
        group.add(cube)
    group.arrange(RIGHT, buff=0.25)
    return group


# 5. 3D VECTOR EMBEDDING SPACE
def create_3d_vector_space_diagram(
    points: Optional[List[Dict[str, Any]]] = None,
) -> VGroup:
    """Creates 2D/3D Vector Embedding Space with labeled points and similarity distances."""
    group = VGroup()
    # 3D Grid planes
    x_axis = Arrow(LEFT * 3.0 + DOWN * 1.5, RIGHT * 3.0 + DOWN * 1.5, color="#94A3B8", stroke_width=2.0, buff=0)
    y_axis = Arrow(LEFT * 3.0 + DOWN * 1.5, LEFT * 3.0 + UP * 1.5, color="#94A3B8", stroke_width=2.0, buff=0)
    x_label = Text("Semantic Dim 1", font_size=11, color="#64748B").next_to(x_axis, DOWN, buff=0.15)
    y_label = Text("Semantic Dim 2", font_size=11, color="#64748B").next_to(y_axis, LEFT, buff=0.15)
    group.add(x_axis, y_axis, x_label, y_label)

    default_points = [
        {"label": "King", "coords": [0.8, 0.8, 0], "color": "#38BDF8"},
        {"label": "Queen", "coords": [1.2, 1.1, 0], "color": "#38BDF8"},
        {"label": "Apple", "coords": [-1.2, -0.6, 0], "color": "#A855F7"},
    ]
    pts_data = points or default_points

    pt_mobs = []
    for pt in pts_data:
        coords = np.array(pt.get("coords", [0, 0, 0]))
        if len(coords) == 2:
            coords = np.array([coords[0], coords[1], 0.0])
        col = pt.get("color", "#38BDF8")
        
        # 3D Glowing sphere point
        dot_glow = Circle(radius=0.24, color=col, fill_color=col, fill_opacity=0.35, stroke_width=1.0).move_to(coords)
        dot_core = Dot(point=coords, radius=0.12, color="#FFFFFF")
        lbl = Text(pt["label"], font_size=13, color="#FFFFFF", weight="BOLD").next_to(dot_glow, UP, buff=0.1)
        
        p_group = VGroup(dot_glow, dot_core, lbl)
        pt_mobs.append(p_group)
        group.add(p_group)

    if len(pt_mobs) >= 2:
        dist_line = DashedLine(pt_mobs[0][1].get_center(), pt_mobs[1][1].get_center(), color="#F59E0B", stroke_width=2.2)
        sim_lbl = Text("Cosine Similarity = 0.94", font_size=11, color="#F59E0B", weight="BOLD").next_to(dist_line, UP, buff=0.1)
        group.add(dist_line, sim_lbl)

    return group


# 6. 3D RETRIEVAL FUNNEL
def create_3d_funnel_retrieval_diagram() -> VGroup:
    """Creates a funnel filtering raw document chunks into prioritized context."""
    group = VGroup()
    top_w = 4.8
    bot_w = 2.2
    h = 2.2
    p1 = np.array([-top_w / 2, h / 2, 0])
    p2 = np.array([top_w / 2, h / 2, 0])
    p3 = np.array([bot_w / 2, -h / 2, 0])
    p4 = np.array([-bot_w / 2, -h / 2, 0])
    funnel = Polygon(p1, p2, p3, p4, color="#38BDF8", fill_color="#0F172A", fill_opacity=0.85, stroke_width=2.5)

    top_ellipse = Ellipse(width=top_w, height=0.45, color="#38BDF8", fill_color="#38BDF8", fill_opacity=0.3, stroke_width=2.0).move_to(np.array([0, h / 2, 0]))
    bot_ellipse = Ellipse(width=bot_w, height=0.35, color="#34D399", fill_color="#34D399", fill_opacity=0.4, stroke_width=2.0).move_to(np.array([0, -h / 2, 0]))

    top_label = Text("10,000+ Raw Chunks", font_size=12, color="#94A3B8").next_to(top_ellipse, UP, buff=0.15)
    mid_label = Text("Vector Similarity Filter", font_size=13, color="#F59E0B", weight="BOLD").move_to(funnel.get_center())
    bot_label = Text("Top-K Context (K=3)", font_size=13, color="#10B981", weight="BOLD").next_to(bot_ellipse, DOWN, buff=0.2)

    group.add(funnel, top_ellipse, bot_ellipse, top_label, mid_label, bot_label)
    return group


# 7. 3D API GATEWAY & MICROSERVICES ARCHITECTURE
def create_3d_api_gateway_diagram() -> VGroup:
    """Creates client -> gateway -> parallel microservices -> 3D database flow."""
    group = VGroup()
    client = create_3d_board_node("Client", width=1.7, height=0.9, color_hex="#38BDF8", font_size=12).shift(LEFT * 4.0)
    gateway = create_3d_board_node("API Gateway", width=2.2, height=1.1, color_hex="#A855F7", font_size=13).shift(LEFT * 1.2)
    s1 = create_3d_board_node("Service A", width=1.8, height=0.8, color_hex="#10B981", font_size=12).shift(RIGHT * 1.8 + UP * 0.7)
    s2 = create_3d_board_node("Service B", width=1.8, height=0.8, color_hex="#10B981", font_size=12).shift(RIGHT * 1.8 + DOWN * 0.7)
    db = create_3d_database_cylinder("DB Vector", color_hex="#F59E0B", width=1.8, height=1.3).shift(RIGHT * 4.4)

    a1 = Arrow(client.get_right(), gateway.get_left(), color="#38BDF8", buff=0.1, stroke_width=2.2)
    a2 = Arrow(gateway.get_right(), s1.get_left(), color="#A855F7", buff=0.1, stroke_width=2.0)
    a3 = Arrow(gateway.get_right(), s2.get_left(), color="#A855F7", buff=0.1, stroke_width=2.0)
    a4 = Arrow(s1.get_right(), db.get_left(), color="#10B981", buff=0.1, stroke_width=2.0)
    a5 = Arrow(s2.get_right(), db.get_left(), color="#10B981", buff=0.1, stroke_width=2.0)

    group.add(client, gateway, s1, s2, db, a1, a2, a3, a4, a5)
    return group


# 8. 3D SUMMARY CARDS
def create_3d_summary_view(items: Optional[List[str]] = None, title: str = "SUMMARY") -> VGroup:
    items = items or [
        "Input Tokens → Embeddings",
        "Self-Attention Mechanism",
        "Multi-Head Transformations",
        "Encoder-Decoder Architecture",
        "Autoregressive Generation",
    ]
    group = VGroup()
    title_mob = Text(title, font_size=20, color="#A855F7", weight="BOLD")
    group.add(title_mob)

    for idx, item_text in enumerate(items, start=1):
        badge = create_3d_board_node(str(idx), width=0.6, height=0.6, color_hex="#38BDF8", font_size=14)
        item_mob = Text(item_text, font_size=14, color="#F8FAFC")
        row = VGroup(badge, item_mob).arrange(RIGHT, buff=0.3)
        group.add(row)

    group.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
    title_mob.center().shift(UP * 0.2)
    return group


# 9. 3D SLIDING WINDOW CHUNKING
def create_3d_chunking_diagram() -> VGroup:
    group = VGroup()
    doc_box = create_3d_board_node("Document Stream", width=6.2, height=1.6, color_hex="#94A3B8", font_size=13)
    c1 = create_3d_board_node("Chunk 1 (Tokens 0-500)", width=2.6, height=1.0, color_hex="#38BDF8", font_size=11).shift(LEFT * 1.4)
    c2 = create_3d_board_node("Chunk 2 (Tokens 400-900)", width=2.6, height=1.0, color_hex="#10B981", font_size=11).shift(RIGHT * 0.8)
    overlap = Text("100-Token Overlap (Shared Context)", font_size=12, color="#F59E0B", weight="BOLD").next_to(doc_box, DOWN, buff=0.25)
    group.add(doc_box, c1, c2, overlap)
    return group


# 10. BIPARTITE SELF-ATTENTION
def create_3d_bipartite_network() -> VGroup:
    tokens = ["I", "love", "AI", "<eos>"]
    colors = ["#38BDF8", "#F59E0B", "#10B981", "#EC4899"]

    left_group = VGroup()
    right_group = VGroup()

    for t in tokens:
        c1 = create_3d_board_node(t, width=1.1, height=0.55, color_hex="#10B981", font_size=12)
        left_group.add(c1)
        c2 = create_3d_board_node(t, width=1.1, height=0.55, color_hex="#10B981", font_size=12)
        right_group.add(c2)

    left_group.arrange(DOWN, buff=0.25).shift(LEFT * 2.6)
    right_group.arrange(DOWN, buff=0.25).shift(RIGHT * 2.6)

    lines_group = VGroup()
    for i, l_box in enumerate(left_group):
        for j, r_box in enumerate(right_group):
            col = colors[(i + j) % len(colors)]
            line = Line(l_box.get_right(), r_box.get_left(), color=col, stroke_width=1.8, stroke_opacity=0.7)
            lines_group.add(line)

    return VGroup(left_group, right_group, lines_group)


# 11. 3D ATTENTION HEATMAP
def create_3d_attention_matrix(size: int = 4, cell_size: float = 0.55, highlight_color: str = "#A855F7") -> VGroup:
    grid = VGroup()
    labels = ["I", "love", "AI", "<eos>"]
    
    for j, lab in enumerate(labels[:size]):
        t = Text(lab, font_size=11, color="#94A3B8").move_to(np.array([j * cell_size, cell_size * 0.8, 0]))
        grid.add(t)

    for i in range(size):
        l_txt = Text(labels[i], font_size=11, color="#94A3B8").move_to(np.array([-cell_size * 0.8, -i * cell_size, 0]))
        grid.add(l_txt)

        for j in range(size):
            opacity = 0.9 if i == j else (0.5 if abs(i - j) == 1 else 0.2)
            cell = RoundedRectangle(
                corner_radius=0.06,
                width=cell_size - 0.04,
                height=cell_size - 0.04,
                color=highlight_color,
                fill_color=highlight_color,
                fill_opacity=opacity,
                stroke_width=1.2,
            )
            cell.move_to(np.array([j * cell_size, -i * cell_size, 0]))
            grid.add(cell)

    grid.center()
    return grid


def create_board_arrow(source_mobject, dest_mobject, color_hex: str = "#94A3B8", buff: float = 0.2) -> Arrow:
    src_pos = source_mobject.get_bottom() if source_mobject.get_y() > dest_mobject.get_y() else source_mobject.get_right()
    dst_pos = dest_mobject.get_top() if source_mobject.get_y() > dest_mobject.get_y() else dest_mobject.get_left()
    return Arrow(src_pos, dst_pos, buff=buff, color=color_hex, stroke_width=2.5, max_tip_length_to_length_ratio=0.25)


def create_data_packet(color_hex: str = "#38BDF8", radius: float = 0.16) -> VGroup:
    core = Dot(radius=radius, color="#FFFFFF")
    glow = Circle(radius=radius * 2.2, color=color_hex, fill_color=color_hex, fill_opacity=0.45, stroke_width=1.5)
    return VGroup(glow, core)
