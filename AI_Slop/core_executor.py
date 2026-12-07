import os
import subprocess
from pathlib import Path
from typing import Callable, Dict, List

from utils import ensure_dir, get_portable_dir, setup_logger


class CoreExecutor:
    """
    Управляет портативным окружением и потоковым запуском скриптов/процессов.
    """

    def __init__(self):
        self.logger = setup_logger("CoreExecutor")

    def get_portable_env(self) -> Dict[str, str]:
        """
        Формирует полный словарь окружения (системные переменные + портативные XDG/Flatpak).
        """
        base_dir = get_portable_dir().resolve()
        ensure_dir(base_dir)

        xdg_data = ensure_dir(base_dir / "data")
        xdg_config = ensure_dir(base_dir / "config")
        xdg_cache = ensure_dir(base_dir / "cache")
        flatpak_user = ensure_dir(base_dir / "flatpak")

        env = os.environ.copy()
        env.update(
            {
                "XDG_DATA_HOME": str(xdg_data),
                "XDG_CONFIG_HOME": str(xdg_config),
                "XDG_CACHE_HOME": str(xdg_cache),
                "FLATPAK_USER_DIR": str(flatpak_user),
            }
        )
        return env

    def run_script_stream(
        self, script_path: Path, on_output_callback: Callable[[str], None] = None
    ) -> int:
        """
        Запускает bash-скрипт в портативном окружении и передает вывод построчно.
        """
        return self.run_process_stream(["bash", str(script_path)], on_output_callback)

    def run_process_stream(
        self, cmd_list: List[str], on_output_callback: Callable[[str], None] = None
    ) -> int:
        """
        Запускает команду с передачей портативного окружения и объединенным stdout/stderr.
        """
        self.logger.info(f"Executing process: {' '.join(cmd_list)}")
        env = self.get_portable_env()

        try:
            process = subprocess.Popen(
                cmd_list,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                env=env,
            )

            if process.stdout is not None:
                for line in iter(process.stdout.readline, ""):
                    clean_line = line.rstrip("\r\n")
                    if clean_line:
                        self.logger.info(clean_line)
                        if on_output_callback:
                            on_output_callback(clean_line)
                process.stdout.close()

            process.wait()
            return process.returncode if process.returncode is not None else -1

        except FileNotFoundError:
            msg = f"Command not found: {cmd_list[0]}"
            self.logger.error(msg)
            if on_output_callback:
                on_output_callback(f"[ERROR] {msg}")
            return -1
        except Exception as e:
            msg = f"Error running process: {e}"
            self.logger.error(msg)
            if on_output_callback:
                on_output_callback(f"[ERROR] {msg}")
            return -1
