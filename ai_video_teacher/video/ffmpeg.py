"""
FFmpeg Audio-Video Compositor & Muxer.
"""

import shutil
import subprocess
from pathlib import Path
from typing import Optional


class VideoAudioCompositor:
    """Muxes Manim video stream with narration audio track into final high-compatibility MP4."""

    def __init__(self):
        self._ffmpeg_bin = self._find_ffmpeg()

    def _find_ffmpeg(self) -> str:
        # Check system PATH
        system_ffmpeg = shutil.which("ffmpeg")
        if system_ffmpeg:
            return system_ffmpeg

        # Check imageio_ffmpeg bundled binary
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            return "ffmpeg"

    def combine(
        self,
        video_path: Path,
        audio_path: Path,
        output_path: Path,
        shortest: bool = False,
    ) -> Path:
        """Combines video and audio into a final MP4."""
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found at: {video_path}")

        cmd = [
            self._ffmpeg_bin,
            "-y",  # Overwrite output
            "-i", str(video_path.resolve()),
        ]

        if audio_path.exists():
            cmd.extend(["-i", str(audio_path.resolve())])
            cmd.extend([
                "-c:v", "copy",
                "-c:a", "aac",
                "-b:a", "192k",
                "-map", "0:v:0",
                "-map", "1:a:0",
            ])
            if shortest:
                cmd.append("-shortest")
        else:
            cmd.extend(["-c:v", "copy"])

        cmd.append(str(output_path))

        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=120,
        )

        if result.returncode != 0:
            # Fallback with re-encoding
            reencode_cmd = [
                self._ffmpeg_bin,
                "-y",
                "-i", str(video_path.resolve()),
                "-i", str(audio_path.resolve()),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "192k",
                str(output_path),
            ]
            subprocess.run(reencode_cmd, check=True, timeout=180)

        return output_path
