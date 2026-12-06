"""
LLM Provider abstraction layer supporting Gemini, OpenAI, and Deterministic Mock providers.
"""

from abc import ABC, abstractmethod
import json
import os
import re
from typing import Dict, Any, Optional


class LLMProvider(ABC):
    """Abstract Base Class for LLM inference providers."""

    @abstractmethod
    async def generate_json(self, system_prompt: str, user_prompt: str, schema_class: Optional[Any] = None) -> Dict[str, Any]:
        """Generate structured JSON response given system and user prompts."""
        pass


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """Helper to cleanly extract JSON even if wrapped in markdown fences."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()
    
    # Try parsing directly
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Match outermost json object or array
    match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    
    raise ValueError(f"Could not extract valid JSON from output:\n{text}")


class MockProvider(LLMProvider):
    """Deterministic Mock Provider for offline execution and fast testing."""

    async def generate_json(self, system_prompt: str, user_prompt: str, schema_class: Optional[Any] = None) -> Dict[str, Any]:
        schema_name = schema_class.__name__ if schema_class else ""
        prompt_lower = (system_prompt + " " + user_prompt).lower()
        
        # 1. Outline Response Schema
        if schema_name == "OutlineResponseSchema" or ("curriculum designer" in prompt_lower and schema_name not in ["SpeakerOutput", "WriterOutput", "VisualOutput"]):
            return {
                "scenes": [
                    {
                        "scene_id": "S1",
                        "title": "The Monolithic Bottleneck in Multimodal Video",
                        "concept": "Single-pass multimodal generation failure modes (context drift, timing desync)",
                        "learning_objective": "Understand why monolithic model generation fails for synchronized video",
                        "prerequisite": "None",
                        "importance": "High",
                        "estimated_duration": "35s",
                        "visual_complexity": "Low"
                    },
                    {
                        "scene_id": "S2",
                        "title": "Hierarchical Multi-Agent Decomposition",
                        "concept": "Decoupling orchestration from execution across specialized workers",
                        "learning_objective": "Identify the core topological stages of fan-out multi-agent architectures",
                        "prerequisite": "S1",
                        "importance": "Critical",
                        "estimated_duration": "45s",
                        "visual_complexity": "Medium"
                    },
                    {
                        "scene_id": "S3",
                        "title": "Parallel Worker Execution & Temporal Merge",
                        "concept": "Deterministic parallel fan-out and audio-anchored timestamp synchronization",
                        "learning_objective": "Learn how the merger aligns asynchronous tracks into a unified timeline",
                        "prerequisite": "S2",
                        "importance": "Critical",
                        "estimated_duration": "40s",
                        "visual_complexity": "High"
                    }
                ]
            }

        # 2. Speaker Agent
        if schema_name == "SpeakerOutput" or "spoken narration" in prompt_lower or "instructor" in prompt_lower:
            scene_id = "S1"
            match = re.search(r'S\d+', user_prompt)
            if match:
                scene_id = match.group(0)
                
            narrations = {
                "S1": "When we try to create educational videos automatically, it is tempting to ask a single system to do everything at once—write the script, time the voiceover, and coordinate every visual element. But when one system juggles all those responsibilities simultaneously, things quickly fall apart. The voiceover loses sync with the ideas, key concepts get dropped, and the structure drifts. To build videos that actually teach effectively, we have to break this overwhelming task into clear, specialized stages.",
                "S2": "To solve this bottleneck, we use a hierarchical multi-agent architecture. Instead of one massive prompt, we start with a central outline that defines the curriculum. Then, we fan out the work simultaneously to three dedicated specialists: one writes the spoken narration, one extracts key visual text, and one designs the motion layout. Because they all follow the same strict blueprint, they can work completely independently without stepping on each other.",
                "S3": "Once our three specialists finish their work, we enter the final stage: temporal merging. Think of this like an automated video editor. The merger takes the recorded voiceover, measures its exact spoken timing, and clamps each visual animation and text overlay directly to those audio anchors. If an animation runs slightly too long, the merger automatically adjusts the pace so everything lands in perfect harmony."
            }
            return {
                "scene_id": scene_id,
                "narration": narrations.get(scene_id, f"In this section, we examine the foundational mechanics of {scene_id}. By separating our pipeline into structured components, we ensure that every concept is presented with crystal clarity.")
            }
            
        # 3. Writer Agent (Educational Visual Typography Designer)
        if schema_name == "WriterOutput" or "typography" in prompt_lower or "text_elements" in prompt_lower:
            scene_id = "S1"
            match = re.search(r'S\d+', user_prompt)
            if match:
                scene_id = match.group(0)
            
            typography_data = {
                "S1": [
                    {"id": "T1_1", "text": "The Monolithic Bottleneck", "action": "WRITE", "position": "top-center", "start_relation": "scene_start", "duration": "1.5s"},
                    {"id": "T1_2", "text": "Single-Prompt Multimodal Generation", "action": "FADE_IN", "position": "mid-top", "start_relation": "after_T1_1", "duration": "1.0s"},
                    {"id": "T1_3", "text": "Context Drift & Desynchronization", "action": "WRITE", "position": "mid-center", "start_relation": "after_T1_2", "duration": "1.2s"},
                    {"id": "T1_4", "text": "Solution: Decoupled Stage Decomposition", "action": "HIGHLIGHT", "position": "bottom-center", "start_relation": "after_T1_3", "duration": "1.5s"}
                ],
                "S2": [
                    {"id": "T2_1", "text": "Hierarchical Multi-Agent Architecture", "action": "WRITE", "position": "top-center", "start_relation": "scene_start", "duration": "1.5s"},
                    {"id": "T2_2", "text": "Central Outline Dispatcher", "action": "FADE_IN", "position": "mid-top", "start_relation": "after_T2_1", "duration": "1.0s"},
                    {"id": "T2_3", "text": "Speaker | Writer | Visual", "action": "FADE_IN", "position": "mid-center", "start_relation": "after_T2_2", "duration": "1.0s"},
                    {"id": "T2_4", "text": "Asynchronous Parallel Fan-Out", "action": "HIGHLIGHT", "position": "bottom-center", "start_relation": "after_T2_3", "duration": "1.2s"}
                ],
                "S3": [
                    {"id": "T3_1", "text": "Temporal Merging & Synchronization", "action": "WRITE", "position": "top-center", "start_relation": "scene_start", "duration": "1.5s"},
                    {"id": "T3_2", "text": "Audio Syllable Anchoring", "action": "FADE_IN", "position": "mid-top", "start_relation": "after_T3_1", "duration": "1.0s"},
                    {"id": "T3_3", "text": "Dynamic Keyframe Alignment", "action": "TRANSFORM", "position": "mid-center", "start_relation": "after_T3_2", "duration": "1.2s"},
                    {"id": "T3_4", "text": "Unified Production Master Manifest", "action": "HIGHLIGHT", "position": "bottom-center", "start_relation": "after_T3_3", "duration": "1.5s"}
                ]
            }
            
            return {
                "scene_id": scene_id,
                "text_elements": typography_data.get(scene_id, [
                    {"id": f"T{scene_id}_1", "text": f"Stage {scene_id} Fundamentals", "action": "WRITE", "position": "top-center", "start_relation": "scene_start", "duration": "1.5s"},
                    {"id": f"T{scene_id}_2", "text": "Isolated Component Execution", "action": "FADE_IN", "position": "mid-center", "start_relation": "scene_start", "duration": "1.0s"}
                ])
            }
            
        # 4. Visual Agent (Educational Animation Director)
        if schema_name == "VisualOutput" or "animation director" in prompt_lower or "visual_actions" in prompt_lower or "digital board" in prompt_lower:
            scene_id = "S1"
            match = re.search(r'S\d+', user_prompt)
            if match:
                scene_id = match.group(0)
                
            actions_by_scene = {
                "S1": [
                    {"step": 1, "action": "WRITE_TEXT", "object_id": "txt_title", "parameters": {"text": "The Monolithic Bottleneck", "position": "top_center", "color": "primary"}, "duration": "1.5s"},
                    {"step": 2, "action": "CREATE_RECTANGLE", "object_id": "box_mono", "parameters": {"label": "Single Monolithic Model", "position": "center", "width": 5.0, "height": 2.5, "color": "primary"}, "duration": "1.0s"},
                    {"step": 3, "action": "DRAW_PATH", "object_id": "path_tasks", "parameters": {"type": "bracket_flow", "from_object": "box_mono", "sub_items": ["Voiceover", "Animation", "Typography", "Timing"], "position": "bottom_center", "color": "subtext"}, "duration": "2.0s"},
                    {"step": 4, "action": "HIGHLIGHT", "object_id": "box_mono", "parameters": {"effect": "shake_and_pulse", "color": "warning"}, "duration": "1.5s"},
                    {"step": 5, "action": "WRITE_TEXT", "object_id": "txt_fail_label", "parameters": {"text": "Context Drift & Desync", "position": "bottom_center", "color": "warning"}, "duration": "1.2s"}
                ],
                "S2": [
                    {"step": 1, "action": "TRANSFORM", "object_id": "txt_title", "parameters": {"new_text": "Hierarchical Multi-Agent Architecture", "position": "top_center", "color": "primary"}, "duration": "1.0s"},
                    {"step": 2, "action": "CREATE_RECTANGLE", "object_id": "node_outline", "parameters": {"label": "Outline Dispatcher", "position": "top_mid", "width": 3.8, "height": 1.4, "color": "primary"}, "duration": "1.2s"},
                    {"step": 3, "action": "CREATE_RECTANGLE", "object_id": "node_speaker", "parameters": {"label": "Speaker Agent", "position": "mid_left", "width": 2.8, "height": 1.4, "color": "secondary"}, "duration": "0.8s"},
                    {"step": 4, "action": "CREATE_RECTANGLE", "object_id": "node_writer", "parameters": {"label": "Writer Agent", "position": "mid_center", "width": 2.8, "height": 1.4, "color": "accent"}, "duration": "0.8s"},
                    {"step": 5, "action": "CREATE_RECTANGLE", "object_id": "node_visual", "parameters": {"label": "Visual Agent", "position": "mid_right", "width": 2.8, "height": 1.4, "color": "#EC4899"}, "duration": "0.8s"},
                    {"step": 6, "action": "CREATE_ARROW", "object_id": "arr_out_to_speaker", "parameters": {"source_id": "node_outline", "destination_id": "node_speaker", "color": "subtext"}, "duration": "0.6s"},
                    {"step": 7, "action": "CREATE_ARROW", "object_id": "arr_out_to_writer", "parameters": {"source_id": "node_outline", "destination_id": "node_writer", "color": "subtext"}, "duration": "0.6s"},
                    {"step": 8, "action": "CREATE_ARROW", "object_id": "arr_out_to_visual", "parameters": {"source_id": "node_outline", "destination_id": "node_visual", "color": "subtext"}, "duration": "0.6s"}
                ],
                "S3": [
                    {"step": 1, "action": "TRANSFORM", "object_id": "txt_title", "parameters": {"new_text": "Temporal Synchronization & Merging", "position": "top_center", "color": "primary"}, "duration": "1.0s"},
                    {"step": 2, "action": "CREATE_RECTANGLE", "object_id": "node_merger", "parameters": {"label": "Merger Agent (Sync Engine)", "position": "bottom_center", "width": 5.0, "height": 1.6, "color": "#8B5CF6"}, "duration": "1.0s"},
                    {"step": 3, "action": "CREATE_ARROW", "object_id": "arr_speaker_to_merge", "parameters": {"source_id": "node_speaker", "destination_id": "node_merger", "color": "secondary"}, "duration": "0.6s"},
                    {"step": 4, "action": "CREATE_ARROW", "object_id": "arr_writer_to_merge", "parameters": {"source_id": "node_writer", "destination_id": "node_merger", "color": "accent"}, "duration": "0.6s"},
                    {"step": 5, "action": "CREATE_ARROW", "object_id": "arr_visual_to_merge", "parameters": {"source_id": "node_visual", "destination_id": "node_merger", "color": "#EC4899"}, "duration": "0.6s"},
                    {"step": 6, "action": "HIGHLIGHT", "object_id": "node_merger", "parameters": {"effect": "glow_border", "color": "#8B5CF6"}, "duration": "1.5s"}
                ]
            }

            return {
                "scene_id": scene_id,
                "title": f"Scene {scene_id}",
                "theme": "dark",
                "palette": {
                    "background": "#0B0F19",
                    "primary": "#3B82F6",
                    "secondary": "#10B981",
                    "accent": "#F59E0B",
                    "warning": "#EF4444",
                    "text": "#F8FAFC",
                    "subtext": "#94A3B8"
                },
                "visual_actions": actions_by_scene.get(scene_id, [
                    {"step": 1, "action": "WRITE_TEXT", "object_id": f"txt_{scene_id}", "parameters": {"text": f"Stage {scene_id}", "position": "top_center", "color": "primary"}, "duration": "1.5s"},
                    {"step": 2, "action": "CREATE_RECTANGLE", "object_id": f"box_{scene_id}", "parameters": {"label": "Active Component", "position": "center", "color": "secondary"}, "duration": "1.0s"}
                ]),
                "elements": [
                    {"element_id": "E1", "element_type": "diagram_node", "description": "Dispatcher Node", "position": "center", "color": "#3B82F6"}
                ],
                "animations": [
                    {"animation_id": "A1", "target_element_id": "E1", "action": "fade_in", "start_time_seconds": 0.5, "duration_seconds": 1.5, "parameters": {}}
                ]
            }

        return {"status": "ok", "scene_id": "S1"}


class OpenAIProvider(LLMProvider):
    """OpenAI API Provider."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model

    async def generate_json(self, system_prompt: str, user_prompt: str, schema_class: Optional[Any] = None) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is not set.")
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=self.api_key)
        
        response = await client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content or "{}"
        return extract_json_from_text(content)


class GeminiProvider(LLMProvider):
    """Google Gemini API Provider."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-1.5-pro"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model

    async def generate_json(self, system_prompt: str, user_prompt: str, schema_class: Optional[Any] = None) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        import urllib.request
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": f"SYSTEM INSTRUCTIONS:\n{system_prompt}\n\nUSER PROMPT:\n{user_prompt}"}
                    ]
                }
            ],
            "generationConfig": {
                "response_mime_type": "application/json"
            }
        }
        
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return extract_json_from_text(text)
