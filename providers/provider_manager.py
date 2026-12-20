from providers.instagram import (
    is_instagram_url,
    download_instagram,
)

from providers.tiktok import (
    is_tiktok_url,
    download_tiktok,
)

from providers.youtube import (
    is_youtube_url,
    download_youtube,
)


# Identifica o provedor responsável pela URL

def get_provider(
    url: str
) -> str | None:

    if is_instagram_url(url):
        return "instagram"

    if is_tiktok_url(url):
        return "tiktok"

    if is_youtube_url(url):
        return "youtube"

    return None


# Seleciona a função de download

def get_downloader(
    provider: str
):

    downloaders = {
        "instagram": download_instagram,
        "tiktok": download_tiktok,
        "youtube": download_youtube,
    }

    return downloaders.get(provider)