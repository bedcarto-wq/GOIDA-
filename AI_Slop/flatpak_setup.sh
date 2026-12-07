#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export FLATPAK_USER_DIR="${SCRIPT_DIR}/portable_data/flatpak"
mkdir -p "${FLATPAK_USER_DIR}"

# Установка flatpak, если отсутствует
if ! command -v flatpak &> /dev/null; then
    echo "flatpak command not found. Attempting to install via dnf..."
    sudo dnf install -y flatpak
else
    echo "flatpak command found. Skipping installation."
fi

# Добавление Flathub в пользовательский каталог
if ! flatpak remotes --user | grep -q "flathub"; then
    echo "Adding Flathub remote..."
    flatpak remote-add --user --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
fi

# Установка Sober
echo "Installing Sober from Flathub..."
flatpak install --user -y flathub org.vinegarhq.Sober

# Проверка user namespaces без падения скрипта
echo "Checking user namespaces..."
sysctl kernel.unprivileged_userns_clone 2>/dev/null || sysctl user.max_user_namespaces 2>/dev/null || echo "Userns sysctl key not found (normal for RED OS)."
