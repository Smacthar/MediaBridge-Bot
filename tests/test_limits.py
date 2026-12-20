from utils.limits import (
    MAX_DOWNLOAD_SIZE,
    DOWNLOAD_TIMEOUT,
    COMPRESSION_TIMEOUT,
    MAX_CONCURRENT_DOWNLOADS,
    MAX_CONCURRENT_COMPRESSIONS,
)


def test_download_size_limit():

    assert MAX_DOWNLOAD_SIZE == 200 * 1024 * 1024


def test_download_timeout():

    assert DOWNLOAD_TIMEOUT == 180


def test_compression_timeout():

    assert COMPRESSION_TIMEOUT == 180


def test_concurrent_download_limit():

    assert MAX_CONCURRENT_DOWNLOADS == 2


def test_concurrent_compression_limit():

    assert MAX_CONCURRENT_COMPRESSIONS == 1