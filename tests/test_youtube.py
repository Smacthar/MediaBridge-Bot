from providers.youtube import (
    is_youtube_url,
    extract_youtube_links,
)


def test_youtube_shorts_url():

    url = "https://www.youtube.com/shorts/ABCDEFGHIJK"

    assert is_youtube_url(url) is True


def test_youtube_mobile_url():

    url = "https://m.youtube.com/shorts/ABCDEFGHIJK"

    assert is_youtube_url(url) is True


def test_youtube_url_with_parameters():

    url = (
        "https://www.youtube.com/shorts/ABCDEFGHIJK"
        "?feature=share"
    )

    assert is_youtube_url(url) is True


def test_invalid_youtube_url():

    url = "https://www.youtube.com/watch?v=ABCDEFGHIJK"

    assert is_youtube_url(url) is False


def test_extract_youtube_link():

    content = (
        "Confira este Short: "
        "https://www.youtube.com/shorts/ABCDEFGHIJK"
    )

    assert extract_youtube_links(content) == [
        "https://www.youtube.com/shorts/ABCDEFGHIJK"
    ]


def test_remove_duplicate_youtube_links():

    url = "https://www.youtube.com/shorts/ABCDEFGHIJK"

    content = f"{url} {url}"

    assert extract_youtube_links(content) == [url]


def test_ignore_text_without_youtube_links():

    assert extract_youtube_links(
        "Olá, pessoal!"
    ) == []


def test_ignore_invalid_video_id():

    url = "https://www.youtube.com/shorts/ABC"

    assert is_youtube_url(url) is False