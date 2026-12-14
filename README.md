# 🧮 botyaracalc

Modern desktop calculator on PyQt5.

## Features

- **Expression engine** with input validation & sanitization, typed results (`CalcResult`) with error handling
- Functions: `sqrt`, `%`, negate; **memory**: M+, M−, MR, MC
- **History panel**
- **Scientific mode** toggle
- **Light / dark** themes
- **RU/EN** interface with language dialog
- Sounds, font size and precision settings — persisted in the OS config directory (see below)

## Run from source

Requires Python **≥ 3.10**.

```bash
pip install -r requirements.txt
python main.py
```

## Config location

Settings and history are stored in the **OS config directory**, not in the
project root:

| OS | Path |
|----|------|
| Windows | `%APPDATA%\botyaracalc\calculator_config.json` |
| macOS | `~/Library/Application Support/botyaracalc/calculator_config.json` |
| Linux | `$XDG_CONFIG_HOME/botyaracalc/calculator_config.json` or `~/.config/botyaracalc/calculator_config.json` |

Override with the `BOTYARACALC_CONFIG_DIR` environment variable (handy for
tests / portable runs). A legacy `calculator_config.json` from the project
root is migrated automatically on first launch.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Build a standalone binary (PyInstaller)

```bash
pip install -r requirements-dev.txt
pyinstaller botyaracalc.spec
```

The binary lands in `dist/` (`botyaracalc` / `botyaracalc.exe`). All runtime
resources from `assets/` (icons) are bundled into the build; the app locates
them via `paths.get_resource_path`, which works both in dev mode and frozen
(PyInstaller `sys._MEIPASS`) mode.

## Releases (auto via CI)

Releases are built automatically by GitHub Actions when a version tag is
pushed. The tag must match `__version__` in `version.py`:

```bash
git tag v2.0.0
git push origin v2.0.0
```

`.github/workflows/release.yml` then builds binaries for Linux, Windows and
macOS, and publishes a GitHub Release with `*.zip` artifacts + `checksums.txt`.
`.github/workflows/ci.yml` runs tests on every push/PR to `main`.

## License

MIT
