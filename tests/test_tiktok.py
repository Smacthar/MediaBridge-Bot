from providers.tiktok import (
    is_tiktok_url,
    extract_tiktok_links,
)


def test_tiktok_video_url():

    url = "https://www.tiktok.com/@usuario/video/123456789"

    assert is_tiktok_url(url) is True


def test_tiktok_short_url():

    url = "https://vm.tiktok.com/ABC123/"

    assert is_tiktok_url(url) is True


def test_tiktok_vt_url():

    url = "https://vt.tiktok.com/ABC123/"

    assert is_tiktok_url(url) is True


def test_invalid_url():

    url = "https://www.instagram.com/reel/ABC123/"

    assert is_tiktok_url(url) is False


def test_extract_tiktok_links():

    content = (
        "Confira este vídeo: "
        "https://www.tiktok.com/@usuario/video/123456789"
    )

    links = extract_tiktok_links(content)

    assert links == [
        "https://www.tiktok.com/@usuario/video/123456789"
    ]


def test_remove_duplicate_links():

    url = "https://vm.tiktok.com/ABC123/"

    content = f"{url} {url}"

    assert extract_tiktok_links(content) == [url]


def test_ignore_invalid_content():

    assert extract_tiktok_links("Olá, mundo!") == []