# VYRON

**One Controller. Total Control.**

VYRON is a Windows controller utility for supported HID gamepads. It provides controller input monitoring, RGB control for supported devices, profiles, button mapping and virtual Xbox 360 controller output.

> **Project status:** Beta. Hardware support and behavior can vary by controller model and firmware.

## Features
- Live controller input tester (sticks, triggers, buttons and D-pad)
- RGB effects and profile management for supported controllers
- Physical-to-XInput button mapping and mapping presets
- Virtual Xbox 360 output through `vgamepad` / ViGEmBus
- Tray behavior and startup options

## Requirements
- Windows 10/11, 64-bit
- Python 3.10+ to run from source
- ViGEmBus driver for virtual Xbox controller output

The Python application dependencies are installed with `pip install -r requirements.txt`. The packaged Windows executable bundles its Python runtime and application dependencies. **ViGEmBus is a separate kernel driver dependency** and is not silently installed by VYRON.

## Run from source
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

## Build the application
On Windows:
```powershell
python -m pip install pyinstaller
build.bat
```
The executable is written to `dist\VYRON.exe`.

## Build the setup wizard
1. Install [Inno Setup 6](https://jrsoftware.org/isinfo.php).
2. Run `build-installer.bat` on Windows.
3. The installer is written to `installer\VYRON_Setup_v1.0.2.exe`.

The wizard supports choosing the installation location, creating shortcuts and launching VYRON after setup. It preserves user profiles and settings during uninstall.

## GitHub Actions
The workflow in `.github/workflows/windows-release.yml` builds the Windows executable and Inno Setup installer on a Windows runner when a version tag such as `v1.0.2` is pushed. It publishes the generated installer as a GitHub Release asset.

## Repository layout
- `main.py` — application entry point
- `vyron/core/` — controller I/O, settings, profiles and mapping logic
- `vyron/backends/` — virtual controller backend
- `vyron/controllers/` — supported controller definitions
- `vyron/effects/` — RGB effect logic
- `vyron/ui/` — PySide6 user interface
- `tests/` — automated tests
- `VYRON.spec` — PyInstaller build configuration
- `VYRON.iss` — Inno Setup wizard definition

## Contributing
Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Bug reports should include Windows version, controller model, connection type (USB/Bluetooth), and relevant logs. Do not include personal data or device serial numbers.

## Security and driver transparency
VYRON does not silently install kernel drivers. Virtual controller output requires a compatible ViGEmBus installation. Review driver sources and installation prompts before approving driver installation.

## License
VYRON is released under the **MIT License**. You may use, copy, modify, merge, publish, distribute, sublicense and sell copies of the software, subject to the conditions in the [`LICENSE`](LICENSE) file. The copyright and permission notice must be included with copies or substantial portions of the software.
