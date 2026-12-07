#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Очистка CRLF и выдача прав на выполнение всем скриптам
for f in ./*.sh; do
    [ -e "$f" ] || continue
    sed -i 's/\r$//' "$f"
    chmod +x "$f"
done

# Создание базовой папки для APK
mkdir -p ./portable_data/apk

# Запуск GUI с передачей всех аргументов (включая --uri)
exec python3 main_gui.py "$@"
