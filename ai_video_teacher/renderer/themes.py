"""
Stunning 3D Dark Neon & Isometric Color Themes.
Provides depth layers, glowing rims, metallic accents, and translucent glassmorphism fills.
"""

from typing import Dict

THEMES: Dict[str, Dict[str, str]] = {
    "dark": {
        "background": "#070A13",      # Deep Void Black/Navy
        "surface": "#0F172A",         # Base Slate
        "surface_glass": "#1E293B",   # Translucent Glassmorphism
        "depth_shadow": "#030712",    # Isometric Extrusion Shadow
        "rim_highlight": "#38BDF8",   # Glowing Rim Light
        "primary": "#38BDF8",         # Electric Cyan (Data / Packets)
        "blue": "#38BDF8",            # Electric Cyan
        "purple": "#A855F7",          # Neon Violet (AI Model / Compute)
        "magenta": "#EC4899",         # Cyber Pink (Transformation)
        "green": "#10B981",           # Emerald (Success / Output)
        "success": "#10B981",         # Emerald
        "yellow": "#F59E0B",          # Amber Gold (Key Concept / Attention)
        "accent": "#F59E0B",          # Amber Gold
        "red": "#EF4444",             # Coral Red (Bottleneck / Error)
        "warning": "#EF4444",         # Coral Red
        "text": "#F8FAFC",            # Crisp Warm White
        "subtext": "#94A3B8",         # Slate Muted Gray
        "node_fill": "#111827",       # 3D Card Face
        "node_side": "#1F2937",       # 3D Extrusion Side
    },
    "blackboard": {
        "background": "#141C16",
        "surface": "#1C2720",
        "surface_glass": "#26352C",
        "depth_shadow": "#0B100C",
        "rim_highlight": "#86EFAC",
        "primary": "#86EFAC",
        "blue": "#93C5FD",
        "purple": "#D8B4FE",
        "magenta": "#F472B6",
        "green": "#86EFAC",
        "success": "#86EFAC",
        "yellow": "#FDE047",
        "accent": "#FDE047",
        "red": "#FCA5A5",
        "warning": "#FCA5A5",
        "text": "#FFFFFF",
        "subtext": "#CBD5E1",
        "node_fill": "#1F2E24",
        "node_side": "#2D4234",
    },
    "whiteboard": {
        "background": "#F8FAFC",
        "surface": "#FFFFFF",
        "surface_glass": "#F1F5F9",
        "depth_shadow": "#CBD5E1",
        "rim_highlight": "#0284C7",
        "primary": "#0284C7",
        "blue": "#0284C7",
        "purple": "#7C3AED",
        "magenta": "#DB2777",
        "green": "#059669",
        "success": "#059669",
        "yellow": "#D97706",
        "accent": "#D97706",
        "red": "#DC2626",
        "warning": "#DC2626",
        "text": "#0F172A",
        "subtext": "#475569",
        "node_fill": "#FFFFFF",
        "node_side": "#E2E8F0",
    },
    "colorful": {
        "background": "#0B0F19",
        "surface": "#1E1B4B",
        "surface_glass": "#312E81",
        "depth_shadow": "#030712",
        "rim_highlight": "#EC4899",
        "primary": "#38BDF8",
        "blue": "#06B6D4",
        "purple": "#8B5CF6",
        "magenta": "#EC4899",
        "green": "#10B981",
        "success": "#10B981",
        "yellow": "#F59E0B",
        "accent": "#F59E0B",
        "red": "#EF4444",
        "warning": "#EF4444",
        "text": "#F8FAFC",
        "subtext": "#94A3B8",
        "node_fill": "#1E1B4B",
        "node_side": "#2E1065",
    }
}


def get_theme(theme_name: str = "dark") -> Dict[str, str]:
    t = theme_name.lower().replace(" ", "_").replace("-", "_")
    if "black" in t:
        return THEMES["blackboard"]
    elif "white" in t:
        return THEMES["whiteboard"]
    elif "color" in t:
        return THEMES["colorful"]
    return THEMES["dark"]
