from providers.provider_manager import (
    get_provider,
    get_downloader,
)

from providers.instagram import download_instagram
from providers.tiktok import download_tiktok
from providers.youtube import download_youtube


def test_instagram_provider():

    url = "https://www.instagram.com/reel/ABC123/"

    assert get_provider(url) == "instagram"


def test_instagram_post_provider():

    url = "https://www.instagram.com/p/ABC123/"

    assert get_provider(url) == "instagram"


def test_tiktok_provider():

    url = "https://www.tiktok.com/@usuario/video/123456789"

    assert get_provider(url) == "tiktok"


def test_tiktok_short_provider():

    url = "https://vm.tiktok.com/ABC123/"

    assert get_provider(url) == "tiktok"


def test_unsupported_provider():

    url = "https://www.youtube.com/watch?v=123456"

    assert get_provider(url) is None


def test_instagram_downloader():

    assert get_downloader("instagram") is download_instagram


def test_tiktok_downloader():

    assert get_downloader("tiktok") is download_tiktok


def test_unknown_downloader():

    assert get_downloader("facebook") is None

def test_youtube_provider():

    url = "https://www.youtube.com/shorts/ABCDEFGHIJK"

    assert get_provider(url) == "youtube"

def test_youtube_downloader():

    assert get_downloader("youtube") is download_youtube