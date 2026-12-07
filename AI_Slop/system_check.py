from pathlib import Path
from utils import get_portable_dir, safe_run_command


def check_os() -> tuple[bool, str]:
    """Читает /etc/os-release и проверяет наличие РЕД ОС (RED OS / redos)."""
    os_release = Path("/etc/os-release")
    try:
        if not os_release.exists():
            return False, "/etc/os-release не найден"
        content = os_release.read_text(encoding="utf-8", errors="replace").lower()
        if "red os" in content or "red_os" in content or "redos" in content:
            return True, "РЕД ОС обнаружена"
        return False, "Не РЕД ОС"
    except Exception as e:
        return False, f"Ошибка чтения os-release: {e}"


def check_vulkan() -> tuple[bool, str]:
    """Проверяет поддержку Vulkan через vulkaninfo --summary."""
    try:
        code, out, err = safe_run_command(["vulkaninfo", "--summary"])
        if code == 0 and out.strip():
            return True, "Vulkan доступен"
        reason = (err or out or "vulkaninfo не найден").strip().splitlines()[0]
        return False, f"Ошибка Vulkan: {reason}"
    except Exception as e:
        return False, f"Ошибка проверки Vulkan: {e}"


def check_flatpak() -> tuple[bool, str]:
    """Проверяет наличие и версию Flatpak."""
    try:
        code, out, err = safe_run_command(["flatpak", "--version"])
        if code == 0 and out.strip():
            return True, out.strip()
        reason = (err or "flatpak не установлен").strip().splitlines()[0]
        return False, reason
    except Exception as e:
        return False, f"Ошибка проверки Flatpak: {e}"


def check_sober() -> tuple[bool, str]:
    """Проверяет установку org.vinegarhq.Sober в портативном FLATPAK_USER_DIR."""
    try:
        flatpak_dir = str((get_portable_dir() / "flatpak").resolve())
        code, out, err = safe_run_command(
            ["flatpak", "info", "--user", "org.vinegarhq.Sober"],
            env={"FLATPAK_USER_DIR": flatpak_dir},
        )
        if code == 0 and out.strip():
            return True, "Sober установлен"
        return False, "Sober не установлен"
    except Exception as e:
        return False, f"Ошибка проверки Sober: {e}"


def check_local_apk() -> tuple[bool, str]:
    """Ищет файлы *.apkm, *.xapk, *.apk в portable_data/apk."""
    try:
        apk_dir = get_portable_dir() / "apk"
        if not apk_dir.is_dir():
            return False, "Папка apk не создана"

        found = []
        for pattern in ("*.apkm", "*.xapk", "*.apk"):
            found.extend(apk_dir.glob(pattern))

        if found:
            return True, f"Найден: {found[0].name}"
        return False, "Файлы APK/APKM не найдены"
    except Exception as e:
        return False, f"Ошибка поиска APK: {e}"


def run_all_checks() -> dict[str, tuple[bool, str]]:
    """Выполняет все 5 проверок и возвращает словарь результатов."""
    return {
        "os": check_os(),
        "vulkan": check_vulkan(),
        "flatpak": check_flatpak(),
        "sober": check_sober(),
        "local_apk": check_local_apk(),
    }
