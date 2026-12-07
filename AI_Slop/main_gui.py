import tkinter as tk
from tkinter import ttk, scrolledtext
import argparse
import threading
from pathlib import Path

from config_manager import ConfigManager
from fflags_editor import FFlagsEditor
from core_executor import CoreExecutor
from roblox_launcher import RobloxLauncher
from system_check import run_all_checks
from utils import get_base_dir


class RedRobloxApp:
    def __init__(self, master: tk.Tk, args):
        self.master = master
        self.master.title("RedRobloxLauncher — РЕД ОС (Sober)")
        self.master.geometry("760x620")
        self.args = args
        self.is_running = False
        self.base_dir = get_base_dir()

        # Иконка окна (если есть assets/icon.png)
        icon_path = self.base_dir / "assets" / "icon.png"
        if icon_path.exists():
            try:
                self._icon = tk.PhotoImage(file=str(icon_path))
                self.master.iconphoto(True, self._icon)
            except Exception:
                pass

        # Инициализация компонентов с правильными зависимостями
        self.config_manager = ConfigManager()
        self.fflags_editor = FFlagsEditor(self.config_manager)
        self.core_executor = CoreExecutor()
        self.roblox_launcher = RobloxLauncher(
            self.config_manager, self.fflags_editor, self.core_executor
        )

        self.setup_gui()
        self.run_all_checks_gui()

        # Автозапуск игры, если передан --uri из браузера
        if self.args.uri:
            self.log_message(f"Получена ссылка из браузера: {self.args.uri}", "INFO")
            self.run_action_thread(lambda: self._task_launch_game(self.args.uri))

    def setup_gui(self):
        main_frame = ttk.Frame(self.master, padding=10)
        main_frame.pack(fill="both", expand=True)

        # Верхняя панель: Статусы + Настройки
        top_pane = ttk.Frame(main_frame)
        top_pane.pack(fill="x", pady=(0, 8))

        self.setup_status_block(top_pane)
        self.setup_settings_block(top_pane)

        # Блок кнопок управления и запуска
        self.setup_action_buttons(main_frame)

        # Окно логов
        self.setup_log_area(main_frame)

    def setup_status_block(self, parent):
        frame = ttk.LabelFrame(parent, text="1. Статус окружения", padding=10)
        frame.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.status_labels = {}
        checks_meta = [
            ("os", "Система (РЕД ОС)"),
            ("vulkan", "Графика Vulkan"),
            ("flatpak", "Пакет Flatpak"),
            ("sober", "Клиент Sober"),
            ("local_apk", "Локальный APK/APKM"),
        ]

        for row_idx, (key, title) in enumerate(checks_meta):
            ttk.Label(frame, text=f"{title}:").grid(
                row=row_idx, column=0, sticky="w", pady=2
            )
            lbl = ttk.Label(frame, text="Проверка...", foreground="gray")
            lbl.grid(row=row_idx, column=1, sticky="w", padx=10, pady=2)
            self.status_labels[key] = lbl

        self.btn_refresh = ttk.Button(
            frame, text="Обновить статус", command=self.run_all_checks_gui
        )
        self.btn_refresh.grid(row=len(checks_meta), column=0, columnspan=2, pady=(8, 0), sticky="ew")

    def setup_settings_block(self, parent):
        frame = ttk.LabelFrame(parent, text="2. Настройки Sober (FFlags)", padding=10)
        frame.pack(side="right", fill="both", expand=True, padx=(6, 0))

        ttk.Label(frame, text="FPS Limit (30–360):").grid(
            row=0, column=0, sticky="w", pady=4
        )
        saved_fps = int(self.config_manager.get("fps_limit", 120))
        self.fps_var = tk.IntVar(value=saved_fps)
        self.fps_spinbox = ttk.Spinbox(
            frame, from_=30, to=360, width=8, textvariable=self.fps_var
        )
        self.fps_spinbox.grid(row=0, column=1, sticky="w", padx=8, pady=4)

        saved_vulkan = bool(self.config_manager.get("vulkan_enabled", True))
        self.vulkan_var = tk.BooleanVar(value=saved_vulkan)
        self.vulkan_check = ttk.Checkbutton(
            frame, text="Предпочитать Vulkan", variable=self.vulkan_var
        )
        self.vulkan_check.grid(row=1, column=0, columnspan=2, sticky="w", pady=4)

        ttk.Button(
            frame, text="Сохранить настройки", command=self.save_settings
        ).grid(row=2, column=0, columnspan=2, pady=(18, 0), sticky="ew")

    def setup_action_buttons(self, parent):
        frame = ttk.LabelFrame(parent, text="3. Установка и запуск", padding=10)
        frame.pack(fill="x", pady=(0, 8))

        setup_row = ttk.Frame(frame)
        setup_row.pack(fill="x", pady=(0, 8))

        ttk.Button(
            setup_row,
            text="1. Инициализация папок",
            command=lambda: self.run_action_thread(
                lambda: self._task_run_script("portable_data_setup.sh")
            ),
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        ttk.Button(
            setup_row,
            text="2. Установить Flatpak и Sober",
            command=lambda: self.run_action_thread(
                lambda: self._task_run_script("flatpak_setup.sh")
            ),
        ).pack(side="left", fill="x", expand=True, padx=4)

        ttk.Button(
            setup_row,
            text="3. Привязать браузер (URI)",
            command=lambda: self.run_action_thread(
                lambda: self._task_run_script("uri_registrar.sh")
            ),
        ).pack(side="left", fill="x", expand=True, padx=(4, 0))

        self.play_button = ttk.Button(
            frame,
            text="ИГРАТЬ В ROBLOX",
            command=lambda: self.run_action_thread(lambda: self._task_launch_game(None)),
        )
        self.play_button.pack(fill="x", ipady=8)

    def setup_log_area(self, parent):
        frame = ttk.LabelFrame(parent, text="Журнал выполнения", padding=6)
        frame.pack(fill="both", expand=True)

        self.log_text = scrolledtext.ScrolledText(
            frame, wrap=tk.WORD, height=14, font=("Monospace", 9), state="disabled"
        )
        self.log_text.pack(fill="both", expand=True)

    # --- Потокобезопасные методы UI ---

    def log_message(self, message: str, level: str = "INFO"):
        text = f"[{level}] {message}" if level else str(message)
        self.master.after(0, self._append_log, text)

    def _append_log(self, text: str):
        self.log_text.configure(state="normal")
        self.log_text.insert(tk.END, text.rstrip() + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state="disabled")

    def _set_status_label(self, key: str, ok: bool, details: str):
        if key not in self.status_labels:
            return
        color = "green" if ok else "red"
        prefix = "OK" if ok else "НЕТ"
        short_info = (details or "").strip().splitlines()[0][:42]
        display = f"{prefix} ({short_info})" if short_info else prefix
        self.status_labels[key].configure(text=display, foreground=color)

    # --- Фоновые задачи ---

    def run_all_checks_gui(self):
        def worker():
            try:
                results = run_all_checks()
                for key, (ok, info) in results.items():
                    self.master.after(0, self._set_status_label, key, ok, info)
            except Exception as exc:
                self.log_message(f"Ошибка проверки системы: {exc}", "ERROR")

        threading.Thread(target=worker, daemon=True).start()

    def save_settings(self):
        try:
            fps = max(30, min(360, int(self.fps_var.get())))
            self.fps_var.set(fps)
            self.config_manager.set("fps_limit", fps)
            self.config_manager.set("vulkan_enabled", bool(self.vulkan_var.get()))
            self.config_manager.save()
            path = self.fflags_editor.apply_fflags()
            self.log_message(f"Настройки сохранены и применены в {path}", "INFO")
        except Exception as exc:
            self.log_message(f"Ошибка сохранения настроек: {exc}", "ERROR")

    def run_action_thread(self, target_func):
        if self.is_running:
            self.log_message("Дождитесь завершения текущей операции.", "WARN")
            return

        self.is_running = True

        def wrapper():
            try:
                target_func()
            except Exception as exc:
                self.log_message(f"Сбой выполнения: {exc}", "ERROR")
            finally:
                self.is_running = False
                self.run_all_checks_gui()

        threading.Thread(target=wrapper, daemon=True).start()

    def _task_run_script(self, script_name: str):
        script_path: Path = self.base_dir / script_name
        self.log_message(f"Запуск скрипта {script_name}...", "INFO")
        code = self.core_executor.run_script_stream(
            script_path, lambda line: self.log_message(line, "")
        )
        self.log_message(f"Скрипт {script_name} завершился с кодом {code}.", "INFO")

    def _task_launch_game(self, uri_link: str = None):
        self.log_message("Подготовка к запуску Roblox (Sober)...", "INFO")
        code = self.roblox_launcher.launch_game(
            uri_link=uri_link,
            on_output_callback=lambda line: self.log_message(line, ""),
        )
        self.log_message(f"Сеанс Sober завершён (код {code}).", "INFO")


def main():
    parser = argparse.ArgumentParser(description="RedRobloxLauncher GUI")
    parser.add_argument("--uri", type=str, default=None, help="Roblox protocol URI")
    args, _ = parser.parse_known_args()

    root = tk.Tk()
    RedRobloxApp(root, args)
    root.mainloop()


if __name__ == "__main__":
    main()
