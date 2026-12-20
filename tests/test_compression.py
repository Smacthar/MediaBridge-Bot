from unittest.mock import patch

import pytest

from utils.compression import (
    compress_video,
    get_video_duration,
)


def test_skip_compression_when_video_fits(tmp_path):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"video-pequeno")

    result = compress_video(video, 1024)

    assert result == video


def test_missing_ffmpeg(tmp_path):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"x" * 2048)

    with patch(
        "utils.compression.shutil.which",
        return_value=None
    ):

        with pytest.raises(RuntimeError):
            compress_video(video, 1024)


def test_invalid_duration(tmp_path):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"x" * 2048)

    with (
        patch(
            "utils.compression.shutil.which",
            return_value="ffmpeg"
        ),
        patch(
            "utils.compression.get_video_duration",
            return_value=0
        )
    ):

        with pytest.raises(ValueError):
            compress_video(video, 1024)


def test_video_too_long(tmp_path):

    video = tmp_path / "video.mp4"
    video.write_bytes(b"x" * 2048)

    with (
        patch(
            "utils.compression.shutil.which",
            return_value="ffmpeg"
        ),
        patch(
            "utils.compression.get_video_duration",
            return_value=3600
        )
    ):

        with pytest.raises(ValueError):
            compress_video(video, 1024)