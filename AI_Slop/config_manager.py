import json
from pathlib import Path
from typing import Any

from utils import ensure_dir, get_portable_dir


class ConfigManager:
    def __init__(self):
        self.config_dir = ensure_dir(Path(get_portable_dir()) / "config")
        self.settings_file = self.config_dir / "settings.json"
        self.default_settings = {
            "fps_limit": 120,
            "vulkan_enabled": True,
            "auto_update": True,
            "custom_args": "",
            "sober_app_id": "org.vinegarhq.Sober",
        }
        self._settings = self.default_settings.copy()
        self._load_settings()

    def _load_settings(self) -> None:
        """Загружает настройки из JSON (UTF-8) или создает файл с настройками по умолчанию."""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self._settings.update(data)
            except Exception as e:
                print(f"Warning: Ошибка чтения {self.settings_file}: {e}. Используются настройки по умолчанию.")
        else:
            self.save()

    def get(self, key: str, default: Any = None) -> Any:
        """Возвращает значение настройки."""
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Устанавливает значение настройки."""
        self._settings[key] = value

    def save(self) -> None:
        """Сохраняет текущие настройки в settings.json (UTF-8)."""
        try:
            ensure_dir(self.config_dir)
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error: Не удалось сохранить {self.settings_file}: {e}")
