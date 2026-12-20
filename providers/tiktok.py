import re

from utils.limits import MAX_DOWNLOAD_SIZE

from pathlib import Path

from yt_dlp import YoutubeDL


# Identifica links convencionais do TikTok

TIKTOK_PATTERN = re.compile(
    r"https?://(?:www\.|m\.)?tiktok\.com/[^\s<>]+"
    r"|https?://(?:vm|vt)\.tiktok\.com/[^\s<>]+",
    re.IGNORECASE,
)


def is_tiktok_url(
    url: str
) -> bool:

    return bool(
        TIKTOK_PATTERN.fullmatch(url)
    )


# Extração de links do TikTok

def extract_tiktok_links(
    content: str
) -> list[str]:

    links = (
        match.group(0).rstrip(".,!?)\"]}")
        for match in TIKTOK_PATTERN.finditer(content)
    )

    return list(dict.fromkeys(links))


# Download do vídeo TikTok

def download_tiktok(
    url: str,
    directory: str,
    max_size: int,
) -> Path:

    if not is_tiktok_url(url):
        raise ValueError("URL do TikTok inválida.")

    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": str(
            Path(directory) / "tiktok.%(ext)s"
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
        for file in Path(directory).glob("tiktok.*")
        if file.is_file()
        and not file.name.endswith(".part")
    ]

    if not files:
        raise FileNotFoundError(
            "Vídeo do TikTok não encontrado após o download."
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