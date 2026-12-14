"""
Пути приложения: ресурсы и пользовательские данные.

Два типа путей, которые нельзя путать:

1. **Ресурсы приложения** (иконка и т.п.) — лежат *внутри* сборки.
   В dev-режиме это папка с исходниками, в PyInstaller-сборке —
   временная папка ``sys._MEIPASS``. Никогда не пишите сюда конфиги.

2. **Конфиг пользователя** — лежит в *папке конфигов ОС*, а не в
   корне проекта и не рядом с exe:
   - Windows: ``%APPDATA%\\botyaracalc``
   - macOS:   ``~/Library/Application Support/botyaracalc``
   - Linux:   ``$XDG_CONFIG_HOME/botyaracalc`` или ``~/.config/botyaracalc``

   Переопределить можно переменной ``BOTYARACALC_CONFIG_DIR``
   (удобно для тестов и portable-запуска).

Старый конфиг из корня проекта (``calculator_config.json`` рядом
с main.py) автоматически мигрирует в новое место при первом запуске.
"""

import os
import shutil
import sys
from pathlib import Path

APP_NAME = "botyaracalc"
CONFIG_FILENAME = "calculator_config.json"
CONFIG_DIR_ENV_VAR = "BOTYARACALC_CONFIG_DIR"


def get_bundle_dir() -> Path:
    """Папка, где лежат ресурсы приложения (dev или PyInstaller)."""
    # PyInstaller onefile: ресурсы распакованы во временную папку _MEIPASS.
    # PyInstaller onedir: sys._MEIPASS тоже указывает на папку сборки.
    meipass = getattr(sys, "_MEIPASS", None)
    if getattr(sys, "frozen", False) and meipass:
        return Path(meipass)
    return Path(__file__).parent


def get_resource_path(*parts: str) -> Path:
    """
    Найти ресурс приложения (например, иконку).

    Ищет по порядку:
    1. ``<bundle>/assets/<name>``  (основное место, см. папку assets/)
    2. ``<bundle>/<name>``         (обратная совместимость)
    3. ``<исходники>/assets/<name>``
    4. ``<исходники>/<name>``

    Возвращает первый *существующий* путь, а если ничего не найдено —
    первый кандидат (чтобы вызывающий код мог проверить ``.exists()``).
    """
    bundle = get_bundle_dir()
    source_dir = Path(__file__).parent
    candidates = [
        bundle / "assets" / Path(*parts),
        bundle / Path(*parts),
        source_dir / "assets" / Path(*parts),
        source_dir / Path(*parts),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def get_config_dir() -> Path:
    """Папка конфигов ОС для приложения (создаётся при записи)."""
    override = os.environ.get(CONFIG_DIR_ENV_VAR)
    if override:
        return Path(override).expanduser()

    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / APP_NAME
        return Path.home() / "AppData" / "Roaming" / APP_NAME

    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME

    # Linux и прочие Unix: XDG Base Directory Specification
    xdg_config_home = os.environ.get("XDG_CONFIG_HOME")
    if xdg_config_home:
        return Path(xdg_config_home) / APP_NAME
    return Path.home() / ".config" / APP_NAME


def get_config_file() -> Path:
    """Полный путь к файлу конфига (в папке конфигов ОС)."""
    return get_config_dir() / CONFIG_FILENAME


def get_legacy_config_file() -> Path:
    """Старый путь конфига: рядом с исходниками (до переезда в папку ОС)."""
    return Path(__file__).parent / CONFIG_FILENAME


def ensure_config_dir() -> Path:
    """Создать папку конфигов, если её ещё нет, и вернуть её путь."""
    config_dir = get_config_dir()
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir


def migrate_legacy_config() -> bool:
    """
    Перенести старый конфиг из корня проекта в папку конфигов ОС.

    Копирует (не удаляет) файл, только если новый конфиг ещё не
    существует. Возвращает True, если миграция была выполнена.
    """
    new_file = get_config_file()
    legacy_file = get_legacy_config_file()

    if new_file == legacy_file:
        return False
    if new_file.exists() or not legacy_file.exists():
        return False

    try:
        new_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(legacy_file, new_file)
        return True
    except OSError as exc:
        print(f"Warning: failed to migrate legacy config {legacy_file}: {exc}")
        return False
