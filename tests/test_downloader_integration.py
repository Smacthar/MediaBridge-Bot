import time

from pathlib import Path
from unittest.mock import patch

import pytest

from utils.downloader import download_with_timeout
from utils.exceptions import MediaProcessError
from utils.exceptions import MediaDownloadTimeout

# Simula um download concluído

def successful_worker(
    connection,
    provider,
    url,
    directory,
    max_size,
):

    try:
        video = Path(directory) / "video.mp4"
        video.write_bytes(b"video-teste")

        connection.send({
            "success": True,
            "path": str(video),
        })

    finally:
        connection.close()


# Simula um download demorado

def slow_worker(
    connection,
    provider,
    url,
    directory,
    max_size,
):

    try:
        time.sleep(4)

        marker = Path(directory) / "download_finalizado.txt"
        marker.write_text("finalizado", encoding="utf-8")

        connection.send({
            "success": True,
            "path": str(marker),
        })

    finally:
        connection.close()


# Simula uma falha de download

def failing_worker(
    connection,
    provider,
    url,
    directory,
    max_size,
):

    try:
        connection.send({
            "success": False,
            "error": "Falha simulada no download.",
        })

    finally:
        connection.close()


# Testa um processo concluído com sucesso

def test_real_process_success(tmp_path):

    with patch(
        "utils.downloader.download_worker",
        successful_worker,
    ):

        result = download_with_timeout(
            provider="instagram",
            url="https://example.com/video",
            directory=str(tmp_path),
            max_size=1024,
            timeout=10,
        )

    assert result.is_file()
    assert result.name == "video.mp4"
    assert result.read_bytes() == b"video-teste"


# Testa o encerramento após timeout

def test_real_process_timeout(tmp_path):

    marker = tmp_path / "download_finalizado.txt"

    with patch(
        "utils.downloader.download_worker",
        slow_worker,
    ):

        start = time.monotonic()

        with pytest.raises(
            MediaDownloadTimeout,
            match="Download excedeu",
        ):

            download_with_timeout(
                provider="instagram",
                url="https://example.com/video",
                directory=str(tmp_path),
                max_size=1024,
                timeout=1,
            )

        elapsed = time.monotonic() - start

    assert elapsed < 8

    time.sleep(3.5)

    assert not marker.exists()


# Testa a propagação de falhas

def test_real_process_failure(tmp_path):

    with patch(
        "utils.downloader.download_worker",
        failing_worker,
    ):

        with pytest.raises(
            MediaProcessError,
            match="Falha simulada no download",
        ):

            download_with_timeout(
                provider="instagram",
                url="https://example.com/video",
                directory=str(tmp_path),
                max_size=1024,
                timeout=10,
            )