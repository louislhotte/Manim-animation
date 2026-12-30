import os
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile

import pygame


def encode(path: Path, frames, fps: int, size: tuple[int, int]):
    """Stream RGB frames to an atomic H.264 export."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".mp4", delete=False) as pending:
        temporary = Path(pending.name)
    try:
        command = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{size[0]}x{size[1]}",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(temporary),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            for surface in frames:
                if surface.get_size() != size:
                    raise ValueError("Unexpected frame dimensions")
                encoder.stdin.write(pygame.image.tobytes(surface, "RGB"))
        if encoder.returncode:
            raise RuntimeError(f"FFmpeg exited with {encoder.returncode}")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
