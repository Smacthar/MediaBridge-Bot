from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import main


@pytest.fixture
def mock_message():

    message = MagicMock()

    message.author.bot = False
    message.guild.id = 123456789

    message.content = ""

    message.delete = AsyncMock()

    return message


@pytest.mark.asyncio
async def test_ignore_bot_messages(
    mock_message
):

    mock_message.author.bot = True

    with patch.object(
        main.bot,
        "process_commands",
        new_callable=AsyncMock
    ) as process_commands:

        await main.on_message(mock_message)

    process_commands.assert_not_awaited()


@pytest.mark.asyncio
async def test_ignore_messages_without_links(
    mock_message
):

    mock_message.content = "Olá, pessoal!"

    with (
        patch(
            "main.extract_instagram_links",
            return_value=[]
        ),
        patch(
            "main.extract_tiktok_links",
            return_value=[]
        ),
        patch.object(
            main.bot,
            "process_commands",
            new_callable=AsyncMock
        ) as process_commands
    ):

        await main.on_message(mock_message)

    process_commands.assert_awaited_once_with(
        mock_message
    )


@pytest.mark.asyncio
async def test_process_instagram_link(
    mock_message
):

    url = "https://www.instagram.com/reel/ABC123/"

    mock_message.content = url

    with (
        patch(
            "main.extract_instagram_links",
            return_value=[url]
        ),
        patch(
            "main.extract_tiktok_links",
            return_value=[]
        ),
        patch(
            "main.process_media",
            new_callable=AsyncMock,
            return_value=True
        ) as process_media,
        patch(
            "main.get_guild_settings",
            return_value={"delete_original": False}
        ),
        patch.object(
            main.bot,
            "process_commands",
            new_callable=AsyncMock
        )
    ):

        await main.on_message(mock_message)

    process_media.assert_awaited_once_with(
        mock_message,
        url
    )


@pytest.mark.asyncio
async def test_remove_original_message(
    mock_message
):

    url = "https://www.instagram.com/reel/ABC123/"

    mock_message.content = url

    with (
        patch(
            "main.extract_instagram_links",
            return_value=[url]
        ),
        patch(
            "main.extract_tiktok_links",
            return_value=[]
        ),
        patch(
            "main.process_media",
            new_callable=AsyncMock,
            return_value=True
        ),
        patch(
            "main.get_guild_settings",
            return_value={"delete_original": True}
        ),
        patch.object(
            main.bot,
            "process_commands",
            new_callable=AsyncMock
        )
    ):

        await main.on_message(mock_message)

    mock_message.delete.assert_awaited_once()


@pytest.mark.asyncio
async def test_keep_original_when_download_fails(
    mock_message
):

    url = "https://vm.tiktok.com/ABC123/"

    mock_message.content = url

    with (
        patch(
            "main.extract_instagram_links",
            return_value=[]
        ),
        patch(
            "main.extract_tiktok_links",
            return_value=[url]
        ),
        patch(
            "main.process_media",
            new_callable=AsyncMock,
            return_value=False
        ),
        patch(
            "main.get_guild_settings",
            return_value={"delete_original": True}
        ),
        patch.object(
            main.bot,
            "process_commands",
            new_callable=AsyncMock
        )
    ):

        await main.on_message(mock_message)

    mock_message.delete.assert_not_awaited()