import re

from utils.limits import MAX_DOWNLOAD_SIZE

from pathlib import Path

from yt_dlp import YoutubeDL


# Identifica links do YouTube Shorts

YOUTUBE_PATTERN = re.compile(
    r"https?://(?:www\.|m\.)?youtube\.com/"
    r"shorts/[A-Za-z0-9_-]{11}/?"
    r"(?:\?[^\s<>]*)?",
    re.IGNORECASE,
)


def is_youtube_url(
    url: str
) -> bool:

    return bool(
        YOUTUBE_PATTERN.fullmatch(url)
    )


# Extração de links do YouTube Shorts

def extract_youtube_links(
    content: str
) -> list[str]:

    links = (
        match.group(0).rstrip(".,!?)\"]}")
        for match in YOUTUBE_PATTERN.finditer(content)
    )

    return list(dict.fromkeys(links))


# Download do YouTube Shorts

def download_youtube(
    url: str,
    directory: str,
    max_size: int,
) -> Path:

    if not is_youtube_url(url):
        raise ValueError(
            "URL do YouTube Shorts inválida."
        )

    options = {
        "format": "bv*[ext=mp4]+ba[ext=m4a]/b",
            "merge_output_format": "mp4",
        "outtmpl": str(
            Path(directory) / "youtube.%(ext)s"
        ),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "max_filesize": MAX_DOWNLOAD_SIZE,
        "retries": 2,
    }

    with YoutubeDL(options) as ydl:
        ydl.extract_info(
            url,
            download=True
        )

    files = [
        file
        for file in Path(directory).glob("youtube.*")
        if file.is_file()
           and file.suffix.lower() in (".mp4", ".mkv", ".webm")
    ]

    if not files:
        raise FileNotFoundError(
            "Vídeo do YouTube Shorts não encontrado após o download."
        )

    video = max(
        files,
        key=lambda file: file.stat().st_size
    )

    if video.stat().st_size > MAX_DOWNLOAD_SIZE:
        raise ValueError(
            "O arquivo ultrapassa o limite máximo de download."
        )

    return video