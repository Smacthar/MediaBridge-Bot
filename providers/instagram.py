import re

from utils.limits import MAX_DOWNLOAD_SIZE

from pathlib import Path

from yt_dlp import YoutubeDL


# Identifica links convencionais do Instagram

INSTAGRAM_PATTERN = re.compile(
    r"https?://(?:www\.)?instagram\.com/[^\s<>]+",
    re.IGNORECASE,
)

#Valida URL
def is_instagram_url(
    url: str
) -> bool:

    return bool(
        INSTAGRAM_PATTERN.match(url)
    )


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


# Extração de links do Instagram

def extract_instagram_links(
    content: str
) -> list[str]:

    links = (
        match.group(0).rstrip(
            ".,!?)\"]}"
        )
        for match in INSTAGRAM_PATTERN.finditer(
            content
        )
    )

    return list(
        dict.fromkeys(links)
    )



# Download do Reel

def download_instagram(
    url: str,
    directory: str,
    max_size: int,
) -> Path:

    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": str(
            Path(directory) / "reel.%(ext)s"
        ),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 2,
        "max_filesize": MAX_DOWNLOAD_SIZE,
        "http_headers": {
            "User-Agent": USER_AGENT,
        },
    }

    with YoutubeDL(options) as ydl:
        ydl.extract_info(
            url,
            download=True
        )

    files = [
        file
        for file in Path(directory).glob(
            "reel.*"
        )
        if file.is_file()
        and not file.name.endswith(".part")
    ]

    if not files:
        raise FileNotFoundError(
            "Vídeo não encontrado após o download."
        )

    video = max(
        files,
        key=lambda file: file.stat().st_size,
    )

    return video