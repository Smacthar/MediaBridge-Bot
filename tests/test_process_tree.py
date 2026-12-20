import multiprocessing
import subprocess
import sys
import time

from pathlib import Path

import psutil

from utils.downloader import stop_process


# Simula um processo que inicia um subprocesso

def worker_with_child(
    directory: str,
) -> None:

    child = subprocess.Popen(
        [
            sys.executable,
            "-c",
            "import time; time.sleep(60)",
        ]
    )

    marker = Path(directory) / "child_pid.txt"
    marker.write_text(
        str(child.pid),
        encoding="utf-8",
    )

    time.sleep(60)


# Aguarda a criação do subprocesso

def wait_for_child(
    marker: Path,
    timeout: float = 10,
) -> int:

    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:

        if marker.exists():

            return int(
                marker.read_text(
                    encoding="utf-8"
                )
            )

        time.sleep(0.1)

    raise TimeoutError(
        "O subprocesso não foi iniciado."
    )


# Testa o encerramento da árvore de processos

def test_stop_process_tree(
    tmp_path,
):

    context = multiprocessing.get_context("spawn")

    process = context.Process(
        target=worker_with_child,
        args=(str(tmp_path),),
    )

    marker = tmp_path / "child_pid.txt"

    child_pid = None

    try:

        process.start()

        child_pid = wait_for_child(marker)

        assert process.is_alive()
        assert psutil.pid_exists(child_pid)

        stop_process(process)

        assert not process.is_alive()

        assert not psutil.pid_exists(child_pid)

    finally:

        if process.is_alive():
            process.terminate()
            process.join(timeout=3)

        if process.is_alive():
            process.kill()
            process.join(timeout=3)

        if child_pid is not None:

            try:
                child = psutil.Process(child_pid)

                child.kill()
                child.wait(timeout=3)

            except psutil.NoSuchProcess:
                pass

        if process.exitcode is not None:
            process.close()