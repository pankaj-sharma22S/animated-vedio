"""
Digital board animation primitives and action translators.
"""

from manim import (
    Write,
    FadeIn,
    FadeOut,
    Create,
    GrowArrow,
    Indicate,
    ReplacementTransform,
    Transform,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    ORIGIN,
)


def get_position_coords(position_str: str):
    """Maps semantic position strings to Manim 3D vectors."""
    pos = position_str.lower()
    if "top-left" in pos or "top_left" in pos:
        return UP * 2.2 + LEFT * 4.0
    elif "top-right" in pos or "top_right" in pos:
        return UP * 2.2 + RIGHT * 4.0
    elif "top-mid" in pos or "top_mid" in pos or "top_center" in pos or "top-center" in pos:
        return UP * 2.0
    elif "mid-left" in pos or "mid_left" in pos or "left-center" in pos or "left_center" in pos:
        return LEFT * 4.0
    elif "mid-right" in pos or "mid_right" in pos or "right-center" in pos or "right_center" in pos:
        return RIGHT * 4.0
    elif "bottom-left" in pos or "bottom_left" in pos:
        return DOWN * 2.2 + LEFT * 4.0
    elif "bottom-right" in pos or "bottom_right" in pos:
        return DOWN * 2.2 + RIGHT * 4.0
    elif "bottom-center" in pos or "bottom_center" in pos or "bottom_mid" in pos or "bottom-mid" in pos:
        return DOWN * 2.0
    elif "top" in pos:
        return UP * 2.6
    elif "bottom" in pos:
        return DOWN * 2.6
    return ORIGIN
