import multiprocessing
import shutil
import subprocess
import time

from pathlib import Path

import psutil
import pytest

from utils.downloader import stop_process


# Inicia o FFmpeg em um processo isolado

def worker_with_ffmpeg(directory: str) -> None:

    ffmpeg = shutil.which("ffmpeg")

    if ffmpeg is None:
        raise RuntimeError("FFmpeg não encontrado.")

    process = subprocess.Popen(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel", "error",
            "-re",
            "-f", "lavfi",
            "-i", "testsrc2=size=320x240:rate=15",
            "-t", "120",
            "-f", "null",
            "-",
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    marker = Path(directory) / "ffmpeg_pid.txt"

    marker.write_text(
        str(process.pid),
        encoding="utf-8",
    )

    process.wait()


# Aguarda a inicialização do FFmpeg

def wait_for_ffmpeg(
    marker: Path,
    timeout: float = 15,
) -> int:

    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:

        if marker.exists():

            return int(
                marker.read_text(encoding="utf-8")
            )

        time.sleep(0.1)

    raise TimeoutError(
        "O FFmpeg não foi iniciado."
    )


# Testa o encerramento da árvore de processos

def test_stop_ffmpeg_process_tree(tmp_path):

    if shutil.which("ffmpeg") is None:
        pytest.skip("FFmpeg não instalado.")

    context = multiprocessing.get_context("spawn")

    worker = context.Process(
        target=worker_with_ffmpeg,
        args=(str(tmp_path),),
    )

    marker = tmp_path / "ffmpeg_pid.txt"

    ffmpeg_pid = None

    try:
        worker.start()

        ffmpeg_pid = wait_for_ffmpeg(marker)

        assert worker.is_alive()
        assert psutil.pid_exists(ffmpeg_pid)

        stop_process(worker)

        assert not worker.is_alive()

        assert not psutil.pid_exists(ffmpeg_pid)

    finally:

        if worker.is_alive():
            worker.terminate()
            worker.join(timeout=3)

        if worker.is_alive():
            worker.kill()
            worker.join(timeout=3)

        if ffmpeg_pid is not None:

            try:
                ffmpeg_process = psutil.Process(ffmpeg_pid)

                ffmpeg_process.kill()
                ffmpeg_process.wait(timeout=3)

            except psutil.NoSuchProcess:
                pass

        if worker.exitcode is not None:
            worker.close()
