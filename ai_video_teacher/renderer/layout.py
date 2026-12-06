"""
Layout Engine and Text Wrapping for Structured Digital Board Rendering.
Prevents text collisions, ensures viewport safe margins, and enforces regional boundaries.
"""

from typing import Tuple, List, Any
from manim import UP, DOWN, LEFT, RIGHT, ORIGIN, np


class BoardLayout:
    """Manages spatial zones and calculates safe coordinates on the digital canvas."""

    HEADER_Y: float = 2.6        # Top zone for Title and Intuition (y in [2.0, 3.2])
    VISUAL_CENTER_Y: float = 0.2 # Main diagram and visual stage (y in [-1.4, 1.6])
    FOOTER_Y: float = -2.6       # Bottom zone for takeaways and anchor labels (y in [-3.2, -2.0])

    MAX_WIDTH: float = 11.5      # 80% viewport width constraint
    SAFE_MARGIN_X: float = 1.2
    SAFE_MARGIN_Y: float = 0.8

    @classmethod
    def wrap_text(cls, text: Any, max_chars_per_line: int = 42) -> str:
        """Wraps long text cleanly across multiple lines to prevent horizontal overflow."""
        if isinstance(text, list):
            text = " ".join(str(item) for item in text)
        elif not isinstance(text, str):
            text = str(text)

        words = text.strip().split()
        if not words:
            return ""

        lines: List[str] = []
        current_line: List[str] = []
        current_len = 0

        for w in words:
            if current_len + len(w) + 1 <= max_chars_per_line:
                current_line.append(w)
                current_len += len(w) + 1
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [w]
                current_len = len(w)

        if current_line:
            lines.append(" ".join(current_line))

        return "\n".join(lines)

    @classmethod
    def get_zone_coords(cls, zone: Any = "visual_center", offset_x: float = 0.0, offset_y: float = 0.0) -> np.ndarray:
        """Returns 3D vector coordinates anchored within the specified spatial zone or raw coordinate list."""
        # If raw coordinate list/tuple e.g. [1.5, 2.0]
        if isinstance(zone, (list, tuple)):
            if len(zone) >= 2 and all(isinstance(v, (int, float)) for v in zone[:2]):
                x = float(zone[0]) + offset_x
                y = float(zone[1]) + offset_y
                z = float(zone[2]) if len(zone) > 2 and isinstance(zone[2], (int, float)) else 0.0
                return np.array([x, y, z])
            else:
                z_str = "_".join(str(v) for v in zone)
        else:
            z_str = str(zone)

        z = z_str.lower().strip()
        if "header" in z or "top" in z:
            base_y = cls.HEADER_Y
        elif "footer" in z or "bottom" in z:
            base_y = cls.FOOTER_Y
        else:
            base_y = cls.VISUAL_CENTER_Y

        if "left" in z:
            base_x = -3.8
        elif "right" in z:
            base_x = 3.8
        else:
            base_x = 0.0

        return np.array([base_x + offset_x, base_y + offset_y, 0.0])
