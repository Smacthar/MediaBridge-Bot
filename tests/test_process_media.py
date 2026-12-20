import asyncio

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import main


@pytest.fixture
def mock_message():

    message = MagicMock()

    message.guild.id = 123456789
    message.guild.filesize_limit = 10 * 1024 * 1024

    message.author.mention = "@Herbert"
    message.author.__str__.return_value = "smacthar"

    message.channel.send = AsyncMock()

    return message


@pytest.mark.asyncio
async def test_instagram_download_success(
    mock_message,
    tmp_path
):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"video-teste")

    with (
        patch(
            "main.get_provider",
            return_value="instagram"
        ),
        patch(
            "main.get_downloader",
            return_value=MagicMock(return_value=video)
        ),
        patch(
            "main.asyncio.to_thread",
            new_callable=AsyncMock,
            return_value=video
        ),
        patch(
            "main.tempfile.TemporaryDirectory",
            return_value=MagicMock(
                __enter__=MagicMock(return_value=str(tmp_path)),
                __exit__=MagicMock(return_value=False)
            )
        )
    ):

        result = await main.process_media(
            mock_message,
            "https://www.instagram.com/reel/ABC123/"
        )

    assert result is True

    mock_message.channel.send.assert_awaited_once()


@pytest.mark.asyncio
async def test_tiktok_download_success(
    mock_message,
    tmp_path
):

    video = tmp_path / "tiktok.mp4"
    video.write_bytes(b"video-teste")

    with (
        patch(
            "main.get_provider",
            return_value="tiktok"
        ),
        patch(
            "main.get_downloader",
            return_value=MagicMock(return_value=video)
        ),
        patch(
            "main.asyncio.to_thread",
            new_callable=AsyncMock,
            return_value=video
        ),
        patch(
            "main.tempfile.TemporaryDirectory",
            return_value=MagicMock(
                __enter__=MagicMock(return_value=str(tmp_path)),
                __exit__=MagicMock(return_value=False)
            )
        )
    ):

        result = await main.process_media(
            mock_message,
            "https://vm.tiktok.com/ABC123/"
        )

    assert result is True

    mock_message.channel.send.assert_awaited_once()


@pytest.mark.asyncio
async def test_unsupported_provider(
    mock_message
):

    with patch(
        "main.get_provider",
        return_value=None
    ):

        result = await main.process_media(
            mock_message,
            "https://example.com/video"
        )

    assert result is False

    mock_message.channel.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_missing_downloader(
    mock_message
):

    with (
        patch(
            "main.get_provider",
            return_value="instagram"
        ),
        patch(
            "main.get_downloader",
            return_value=None
        )
    ):

        result = await main.process_media(
            mock_message,
            "https://www.instagram.com/reel/ABC123/"
        )

    assert result is False

    mock_message.channel.send.assert_not_awaited()