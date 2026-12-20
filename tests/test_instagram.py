from providers.instagram import (
    extract_instagram_links
)


def test_extract_single_reel():

    content = (
        "Confira este Reel "
        "https://www.instagram.com/reel/ABC123/"
    )

    links = extract_instagram_links(
        content
    )

    assert links == [
        "https://www.instagram.com/reel/ABC123/"
    ]


def test_extract_post():

    content = (
        "Confira este post "
        "https://www.instagram.com/p/XYZ789/"
    )

    links = extract_instagram_links(
        content
    )

    assert links == [
        "https://www.instagram.com/p/XYZ789/"
    ]


def test_remove_duplicate_links():

    content = (
        "https://www.instagram.com/reel/ABC123/ "
        "https://www.instagram.com/reel/ABC123/"
    )

    links = extract_instagram_links(
        content
    )

    assert len(links) == 1


def test_ignore_text_without_links():

    content = (
        "Olá mundo"
    )

    links = extract_instagram_links(
        content
    )

    assert links == []


def test_remove_trailing_characters():

    content = (
        "https://www.instagram.com/reel/ABC123/."
    )

    links = extract_instagram_links(
        content
    )

    assert links == [
        "https://www.instagram.com/reel/ABC123/"
    ]