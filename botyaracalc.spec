# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for botyaracalc (onefile build).

Build locally:
    pip install -r requirements-dev.txt
    pyinstaller botyaracalc.spec

CI builds the same spec on Linux / Windows / macOS for every git tag
(see .github/workflows/release.yml). All runtime resources from
``assets/`` are bundled via ``datas`` so the frozen app finds them
through ``paths.get_resource_path`` (``sys._MEIPASS``).
"""

import sys
from pathlib import Path

PROJECT_DIR = Path(SPECPATH)  # noqa: F821 - provided by PyInstaller
sys.path.insert(0, str(PROJECT_DIR))

from version import __version__  # noqa: E402
ASSETS_DIR = PROJECT_DIR / "assets"

# Bundle every resource from assets/ (icon.png, icon.ico, ...).
datas = []
if ASSETS_DIR.is_dir():
    datas.append((str(ASSETS_DIR), "assets"))

# Platform-specific executable icon (fall back to no icon if missing).
_ICON_CANDIDATES = {
    "win32": ASSETS_DIR / "icon.ico",
    "darwin": ASSETS_DIR / "icon.icns",
}
_default_icon = _ICON_CANDIDATES.get(sys.platform, ASSETS_DIR / "icon.png")
icon = str(_default_icon) if _default_icon.exists() else None


a = Analysis(  # noqa: F821
    [str(PROJECT_DIR / "main.py")],
    pathex=[str(PROJECT_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)  # noqa: F821

exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="botyaracalc",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # windowed app (no console window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon,
)
