import pytest

from utils.exceptions import (
    MediaDownloadError,
    MediaDownloadTimeout,
    MediaFileNotFound,
    MediaProviderError,
    MediaProcessError,
)


def test_download_error():

    error = MediaDownloadError("Falha no download")

    assert isinstance(error, Exception)


def test_download_timeout():

    error = MediaDownloadTimeout("Tempo excedido")

    assert isinstance(error, MediaDownloadError)


def test_file_not_found():

    error = MediaFileNotFound("Arquivo não encontrado")

    assert isinstance(error, MediaDownloadError)


def test_provider_error():

    error = MediaProviderError("Provider inválido")

    assert isinstance(error, MediaDownloadError)


def test_process_error():

    error = MediaProcessError("Falha interna")

    assert isinstance(error, MediaDownloadError)