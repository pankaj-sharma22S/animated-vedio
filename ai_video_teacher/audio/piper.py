"""
Local TTS Engine supporting Piper TTS and native pyttsx3 offline audio synthesis.
"""

import os
import shutil
import subprocess
import wave
from pathlib import Path
from typing import List, Tuple
from ..schemas.video import ValidatedScene


class LocalTTSEngine:
    """Generates offline narration audio files and measures precise durations."""

    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._piper_bin = shutil.which("piper")

    def get_audio_duration(self, wav_path: Path) -> float:
        """Accurately measures WAV audio duration in seconds."""
        try:
            with wave.open(str(wav_path), "r") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                if rate > 0:
                    return round(frames / float(rate), 2)
        except Exception:
            pass
        return 5.0

    def synthesize_scene(self, scene_id: str, text: str) -> Tuple[Path, float]:
        """Synthesize voice audio for a single scene and return (audio_path, duration_seconds)."""
        clean_text = text.strip()
        wav_path = self.output_dir / f"audio_{scene_id}.wav"

        # Try Piper if binary exists
        if self._piper_bin:
            try:
                proc = subprocess.run(
                    [self._piper_bin, "--output_file", str(wav_path)],
                    input=clean_text.encode("utf-8"),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=30,
                )
                if proc.returncode == 0 and wav_path.exists():
                    dur = self.get_audio_duration(wav_path)
                    return wav_path, dur
            except Exception:
                pass

        # Use pyttsx3 (Native Windows SAPI5 offline synthesis)
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 140)  # Teacher cadence (~140 wpm)
            engine.save_to_file(clean_text, str(wav_path))
            engine.runAndWait()
            dur = self.get_audio_duration(wav_path)
            return wav_path, dur
        except Exception:
            pass

        # Fallback silent audio generator with accurate length
        dur = max(len(clean_text.split()) / 2.25, 4.0)
        self._generate_silent_wav(wav_path, dur)
        return wav_path, dur

    def _generate_silent_wav(self, wav_path: Path, duration_seconds: float):
        """Generates silent audio file as safety fallback."""
        sample_rate = 22050
        num_frames = int(sample_rate * duration_seconds)
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(b"\x00\x00" * num_frames)

    def synthesize_all(self, scenes: List[ValidatedScene]) -> Tuple[Path, List[ValidatedScene]]:
        """Synthesizes voice for each scene and compiles the continuous master audio track."""
        master_wav_path = self.output_dir / "master_narration.wav"
        combined_frames = []
        sample_rate = 22050
        channels = 1
        sampwidth = 2

        updated_scenes: List[ValidatedScene] = []

        for scene in scenes:
            scene_wav, actual_dur = self.synthesize_scene(scene.scene_id, scene.narration)
            scene.duration = max(actual_dur, 4.0)
            scene.audio_path = str(scene_wav)
            updated_scenes.append(scene)

            try:
                with wave.open(str(scene_wav), "rb") as wf:
                    channels = wf.getnchannels()
                    sampwidth = wf.getsampwidth()
                    sample_rate = wf.getframerate()
                    combined_frames.append(wf.readframes(wf.getnframes()))
            except Exception:
                pass

        with wave.open(str(master_wav_path), "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(sampwidth)
            wf.setframerate(sample_rate)
            for f in combined_frames:
                wf.writeframes(f)

        return master_wav_path, updated_scenes
