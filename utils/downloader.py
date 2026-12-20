import multiprocessing
import time
import traceback

from pathlib import Path

import psutil

from utils.limits import DOWNLOAD_TIMEOUT


# Executa o download em um processo isolado

def download_worker(
    connection,
    provider: str,
    url: str,
    directory: str,
    max_size: int,
) -> None:

    try:
        from providers.provider_manager import get_downloader

        downloader = get_downloader(provider)

        if downloader is None:
            raise ValueError(
                f"Downloader não encontrado: {provider}"
            )

        video_path = downloader(
            url,
            directory,
            max_size,
        )

        connection.send({
            "success": True,
            "path": str(video_path),
        })

    except Exception as error:

        try:
            connection.send({
                "success": False,
                "error": str(error),
                "traceback": traceback.format_exc(),
            })

        except (BrokenPipeError, OSError):
            pass

    finally:
        connection.close()


# Encerra o processo e seus subprocessos

def stop_process(process) -> None:

    if not process.is_alive():
        return

    try:
        parent = psutil.Process(process.pid)

        children = parent.children(recursive=True)

        for child in children:
            try:
                child.terminate()
            except psutil.NoSuchProcess:
                pass

        process.terminate()

        process.join(timeout=3)

        alive = psutil.wait_procs(
            children,
            timeout=3,
        )[1]

        for child in alive:
            try:
                child.kill()
            except psutil.NoSuchProcess:
                pass

        if process.is_alive():
            process.kill()
            process.join(timeout=3)

    except psutil.NoSuchProcess:
        pass

    if process.is_alive():
        raise RuntimeError(
            "Não foi possível encerrar o processo de download."
        )


# Controla o download e seu tempo máximo

def download_with_timeout(
    provider: str,
    url: str,
    directory: str,
    max_size: int,
    timeout: int = DOWNLOAD_TIMEOUT,
) -> Path:

    if timeout <= 0:
        raise ValueError(
            "O timeout deve ser maior que zero."
        )

    if max_size <= 0:
        raise ValueError(
            "O tamanho máximo deve ser maior que zero."
        )

    context = multiprocessing.get_context("spawn")

    parent_connection, child_connection = context.Pipe(
        duplex=False
    )

    process = context.Process(
        target=download_worker,
        args=(
            child_connection,
            provider,
            url,
            directory,
            max_size,
        ),
    )

    process.daemon = False

    try:
        process.start()

        child_connection.close()

        deadline = time.monotonic() + timeout

        while True:

            remaining = deadline - time.monotonic()

            if remaining <= 0:

                stop_process(process)

                raise TimeoutError(
                    f"Download excedeu o limite de {timeout} segundos."
                )

            if parent_connection.poll(
                min(remaining, 0.2)
            ):

                result = parent_connection.recv()

                process.join(timeout=3)

                if process.is_alive():
                    stop_process(process)

                if not result["success"]:
                    raise RuntimeError(
                        result["error"]
                    )

                video_path = Path(
                    result["path"]
                )

                if not video_path.is_file():
                    raise FileNotFoundError(
                        "Arquivo não encontrado após o download."
                    )

                return video_path

            if not process.is_alive():

                if parent_connection.poll():
                    continue

                raise RuntimeError(
                    "O processo terminou sem retornar um resultado."
                )

    finally:

        if process.is_alive():
            stop_process(process)

        parent_connection.close()
        child_connection.close()

        if process.exitcode is not None:
            process.close()