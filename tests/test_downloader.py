from unittest.mock import MagicMock, patch

import pytest

from utils.downloader import (
    download_worker,
    download_with_timeout,
    stop_process,
)


# Valida o tempo máximo

def test_invalid_timeout():

    with pytest.raises(ValueError):

        download_with_timeout(
            provider="instagram",
            url="https://www.instagram.com/reel/ABC123/",
            directory="temp",
            max_size=1024,
            timeout=0,
        )


# Valida o tamanho máximo

def test_invalid_max_size():

    with pytest.raises(ValueError):

        download_with_timeout(
            provider="instagram",
            url="https://www.instagram.com/reel/ABC123/",
            directory="temp",
            max_size=0,
        )


# Verifica o encerramento de processos

def test_stop_process():

    process = MagicMock()
    process.pid = 1234

    process.is_alive.side_effect = [
        True,
        False,
        False,
    ]

    parent = MagicMock()
    parent.children.return_value = []

    with (
        patch(
            "utils.downloader.psutil.Process",
            return_value=parent,
        ),
        patch(
            "utils.downloader.psutil.wait_procs",
            return_value=([], []),
        ),
    ):

        stop_process(process)

    process.terminate.assert_called_once()
    process.kill.assert_not_called()


def test_stop_process_force_kill():

    process = MagicMock()
    process.pid = 1234

    process.is_alive.side_effect = [
        True,
        True,
        False,
    ]

    parent = MagicMock()
    parent.children.return_value = []

    with (
        patch(
            "utils.downloader.psutil.Process",
            return_value=parent,
        ),
        patch(
            "utils.downloader.psutil.wait_procs",
            return_value=([], []),
        ),
    ):

        stop_process(process)

    process.terminate.assert_called_once()
    process.kill.assert_called_once()


# Verifica a seleção do Provider

def test_download_worker_success(tmp_path):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"video-teste")

    connection = MagicMock()

    downloader = MagicMock(
        return_value=video
    )

    with patch(
        "providers.provider_manager.get_downloader",
        return_value=downloader,
    ):

        download_worker(
            connection,
            "instagram",
            "https://www.instagram.com/reel/ABC123/",
            str(tmp_path),
            1024,
        )

    result = connection.send.call_args.args[0]

    assert result["success"] is True
    assert result["path"] == str(video)

    connection.close.assert_called_once()


# Verifica falhas do Provider

def test_download_worker_failure(tmp_path):

    connection = MagicMock()

    with patch(
        "providers.provider_manager.get_downloader",
        return_value=None,
    ):

        download_worker(
            connection,
            "desconhecido",
            "https://example.com/video",
            str(tmp_path),
            1024,
        )

    result = connection.send.call_args.args[0]

    assert result["success"] is False
    assert result["type"] == "provider"
    assert "Downloader não encontrado" in result["error"]

    connection.close.assert_called_once()


def test_stop_process_force_kill():

    process = MagicMock()
    process.pid = 1234

    process.is_alive.side_effect = [
        True,
        True,
        False,
    ]

    parent = MagicMock()
    parent.children.return_value = []

    with (
        patch(
            "utils.downloader.psutil.Process",
            return_value=parent,
        ),
        patch(
            "utils.downloader.psutil.wait_procs",
            return_value=([], []),
        ),
    ):

        stop_process(process)

    process.terminate.assert_called_once()
    process.kill.assert_called_once()
    assert process.join.call_count == 2