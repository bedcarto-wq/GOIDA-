import shlex
from pathlib import Path
from typing import Callable, Optional

from core_executor import CoreExecutor
from utils import get_portable_dir, setup_logger


class RobloxLauncher:
    """
    Управляет установкой локального APK/APKM и запуском Roblox через Sober (Flatpak).
    """

    def __init__(self, config, fflags, executor: CoreExecutor):
        self.config = config
        self.fflags = fflags
        self.executor = executor
        self.logger = setup_logger("RobloxLauncher")

    def _get_app_id(self) -> str:
        if hasattr(self.config, "get"):
            return self.config.get("sober_app_id", "org.vinegarhq.Sober")
        return "org.vinegarhq.Sober"

    def install_local_apk_if_present(
        self, on_output_callback: Optional[Callable[[str], None]] = None
    ) -> bool:
        """
        Ищет .apkm/.xapk/.apk в portable_data/apk и устанавливает в Sober.
        """
        apk_dir = get_portable_dir().resolve() / "apk"
        if not apk_dir.exists():
            return False

        potential_files = (
            list(apk_dir.glob("*.apkm"))
            + list(apk_dir.glob("*.xapk"))
            + list(apk_dir.glob("*.apk"))
        )

        if not potential_files:
            self.logger.info(f"Локальные файлы APK/APKM не найдены в {apk_dir}")
            return False

        local_apk_path = potential_files[0]
        app_id = self._get_app_id()
        msg = f"Найден локальный пакет {local_apk_path.name}. Запуск установки в Sober..."
        self.logger.info(msg)
        if on_output_callback:
            on_output_callback(msg)

        cmd = [
            "flatpak",
            "run",
            "--user",
            app_id,
            "--install",
            str(local_apk_path),
        ]

        return_code = self.executor.run_process_stream(cmd, on_output_callback)
        if return_code == 0:
            done_msg = "Установка локального APK завершена успешно."
            self.logger.info(done_msg)
            if on_output_callback:
                on_output_callback(done_msg)
            return True

        err_msg = f"Ошибка установки локального APK (код {return_code})."
        self.logger.error(err_msg)
        if on_output_callback:
            on_output_callback(f"[ERROR] {err_msg}")
        return False

    def launch_game(
        self,
        uri_link: Optional[str] = None,
        on_output_callback: Optional[Callable[[str], None]] = None,
    ) -> int:
        """
        Применяет FFlags, при необходимости ставит локальный APK и запускает Sober.
        """
        self.logger.info("Запуск последовательности старта Roblox...")

        # 1. Применяем FFlags
        self.fflags.apply_fflags()

        # 2. Устанавливаем локальный APK, если он есть
        self.install_local_apk_if_present(on_output_callback)

        # 3. Формируем команду запуска Sober
        app_id = self._get_app_id()
        launch_cmd = ["flatpak", "run", "--user", app_id]

        custom_args = ""
        if hasattr(self.config, "get"):
            custom_args = str(self.config.get("custom_args", "") or "").strip()
        if custom_args:
            launch_cmd.extend(shlex.split(custom_args))

        if uri_link:
            launch_cmd.append(uri_link)

        self.logger.info(f"Команда запуска: {' '.join(launch_cmd)}")
        return_code = self.executor.run_process_stream(launch_cmd, on_output_callback)

        if return_code == 0:
            self.logger.info("Sober завершил работу штатно.")
        else:
            self.logger.error(f"Sober завершился с кодом {return_code}.")

        return return_code
