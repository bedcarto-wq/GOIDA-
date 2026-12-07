from pathlib import Path
import logging
import subprocess
import os

def get_base_dir() -> Path:
    """Возвращает директорию, в которой находится текущий файл."""
    return Path(__file__).resolve().parent

def get_portable_dir() -> Path:
    """Возвращает путь к портативным данным."""
    return get_base_dir() / 'portable_data'

def ensure_dir(path: Path) -> Path:
    """Создает директорию, если она не существует, и возвращает ее путь."""
    path.mkdir(parents=True, exist_ok=True)
    return path

def setup_logger(name: str = 'RedRoblox') -> logging.Logger:
    """Настраивает логгер, который пишет в файл в get_portable_dir() / 'logs' / 'launcher.log' и в StreamHandler."""
    log_dir = get_portable_dir() / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / 'launcher.log'

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Очищаем существующие хендлеры, чтобы избежать дублирования логов
    if logger.hasHandlers():
        logger.handlers.clear()

    # Файловый хендлер
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Stream хендлер (для вывода в консоль)
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)
    stream_formatter = logging.Formatter('%(levelname)s: %(message)s')
    stream_handler.setFormatter(stream_formatter)
    logger.addHandler(stream_handler)
    
    return logger

def safe_run_command(cmd_list: list, env: dict = None) -> tuple[int, str, str]:
    """
    Безопасно выполняет команду.
    Возвращает кортеж (код_выхода, stdout, stderr).
    В случае ошибки (FileNotFoundError/Exception) возвращает (-1, '', str(e)).
    """
    try:
        result = subprocess.run(
            cmd_list, 
            capture_output=True, 
            text=True, 
            check=False, 
            encoding='utf-8'
        )
        return (result.returncode, result.stdout, result.stderr)
    except FileNotFoundError as e:
        return (-1, '', f"FileNotFoundError: {e}")
    except Exception as e:
        return (-1, '', str(e))
