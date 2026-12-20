from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import main


@pytest.fixture
def mock_message():

    message = MagicMock()

    message.id = 123456789
    message.guild.id = 987654321
    message.guild.filesize_limit = 25 * 1024 * 1024

    message.author.bot = False
    message.author.mention = "@Herbert"

    message.channel.send = AsyncMock()
    message.delete = AsyncMock()

    return message


# Impede uploads duplicados sem compressão

@pytest.mark.asyncio
async def test_single_upload_without_compression(
    mock_message,
    tmp_path,
):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"video-pequeno")

    url = "https://www.instagram.com/reel/ABC123/"

    with (
        patch(
            "main.get_provider",
            return_value="instagram",
        ),
        patch(
            "main.get_downloader",
            return_value=MagicMock(),
        ),
        patch(
            "main.asyncio.to_thread",
            new_callable=AsyncMock,
            return_value=video,
        ),
        patch(
            "main.tempfile.TemporaryDirectory",
        ) as temp_directory,
    ):

        temp_directory.return_value.__enter__.return_value = str(
            tmp_path
        )

        result = await main.process_media(
            mock_message,
            url,
        )

    assert result is True

    mock_message.channel.send.assert_awaited_once()


# Impede uploads duplicados após compressão

@pytest.mark.asyncio
async def test_single_upload_after_compression(
    mock_message,
    tmp_path,
):

    original_video = tmp_path / "original.mp4"
    original_video.write_bytes(b"x" * 2048)

    compressed_video = tmp_path / "compressed.mp4"
    compressed_video.write_bytes(b"x" * 512)

    mock_message.guild.filesize_limit = (
            main.MAX_UPLOAD_MARGIN + 1024
    )

    url = "https://www.youtube.com/shorts/ABCDEFGHIJK"

    async def mock_to_thread(
        function,
        *args,
        **kwargs,
    ):

        if function is main.compress_video:
            return compressed_video

        return original_video

    with (
        patch(
            "main.get_provider",
            return_value="youtube",
        ),
        patch(
            "main.get_downloader",
            return_value=MagicMock(),
        ),
        patch(
            "main.asyncio.to_thread",
            side_effect=mock_to_thread,
        ),
        patch(
            "main.tempfile.TemporaryDirectory",
        ) as temp_directory,
    ):

        temp_directory.return_value.__enter__.return_value = str(
            tmp_path
        )

        result = await main.process_media(
            mock_message,
            url,
        )

    assert result is True

    mock_message.channel.send.assert_awaited_once()