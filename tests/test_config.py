from main import (
    get_guild_settings
)


def test_default_config():

    settings = get_guild_settings(
        999999999
    )

    assert settings[
        "delete_original"
    ] is True