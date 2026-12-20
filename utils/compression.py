import json
import math
import shutil
import subprocess

from pathlib import Path

from utils.limits import COMPRESSION_TIMEOUT


# Identifica a duração do vídeo

def get_video_duration(video_path: Path) -> float:

    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        str(video_path),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )

    data = json.loads(result.stdout)
    duration = float(data["format"]["duration"])

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Duração inválida do vídeo.")

    return duration


# Compressão automática com FFmpeg

def compress_video(
    video_path: Path,
    max_size: int,
) -> Path:

    if video_path.stat().st_size <= max_size:
        return video_path

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg ou FFprobe não encontrado.")

    duration = get_video_duration(video_path)

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError(
            "Duração inválida do vídeo."
        )

    target_size = int(max_size * 0.90)
    total_bitrate = int(target_size * 8 / duration)

    audio_bitrate = 96_000
    video_bitrate = total_bitrate - audio_bitrate

    if video_bitrate < 100_000:
        raise ValueError(
            "O vídeo é muito longo para o limite de upload."
        )

    output_path = video_path.with_name(
        f"{video_path.stem}_compressed.mp4"
    )

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-map", "0:v:0",
        "-map", "0:a:0?",
        "-c:v", "libx264",
        "-b:v", str(video_bitrate),
        "-preset", "fast",
        "-c:a", "aac",
        "-b:a", str(audio_bitrate),
        "-movflags", "+faststart",
        str(output_path),
    ]

    try:
        subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=COMPRESSION_TIMEOUT,
        )

        if not output_path.exists():
            raise FileNotFoundError(
                "Arquivo comprimido não foi gerado."
            )

        if output_path.stat().st_size > max_size:
            raise ValueError(
                "O vídeo continua acima do limite após a compressão."
            )

        return output_path

    except Exception:
        output_path.unlink(missing_ok=True)
        raise