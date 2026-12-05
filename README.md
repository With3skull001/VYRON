<div align="center">

<img src="docs/images/vyron-banner.jpg" alt="VYRON – One Controller. Total Control." width="100%">

# VYRON

**One Controller. Total Control.**

[![Version](https://img.shields.io/badge/version-1.0.2--beta-9b5cff)](https://github.com/With3skull001/VYRON/releases)
[![Windows](https://img.shields.io/badge/platform-Windows%2010%2F11-22c9e8)](https://github.com/With3skull001/VYRON)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-7768ff.svg)](LICENSE)

</div>

VYRON is a Windows controller utility for supported HID gamepads. It combines live input monitoring, RGB control, profile management, button mapping and virtual Xbox 360 controller output in one desktop application.

> **Project status: Beta.** Hardware support and behavior can vary by controller model, connection type and firmware.

## Features

| Feature | What it does |
|---|---|
| **Live Input Tester** | Displays stick axes, triggers, buttons and D-pad input |
| **RGB Studio** | Controls supported controller lighting and effects |
| **Mapping Studio** | Maps physical controls to virtual Xbox controls and offers presets |
| **Profiles** | Saves, loads, imports and exports controller configurations |
| **Virtual Controller** | Routes physical input to a virtual Xbox 360 controller through ViGEmBus |
| **System tray** | Supports tray behavior, startup options and profile auto-load |

## Screenshots

The banner above is VYRON's brand artwork, not an application screenshot. Real application screenshots will be added here after the first public build is captured, so the repository does not misrepresent concept art as running software.

<!-- Add verified application captures here, for example:
![VYRON Dashboard](docs/images/dashboard.png)
![VYRON Input Tester](docs/images/input-tester.png)
![VYRON Mapping Studio](docs/images/mapping-studio.png)
-->

## Download and installation

**Recommended:** download the Windows installer from the [GitHub Releases page](https://github.com/With3skull001/VYRON/releases).

1. Open the latest VYRON release.
2. Download `VYRON_Setup_v1.0.2.exe`.
3. Run the setup wizard and follow the instructions.
4. Start VYRON from the Start menu or desktop shortcut.

The setup wizard installs the application and preserves per-user VYRON profiles and settings when the application is uninstalled.

### Virtual controller driver

Virtual Xbox 360 output requires a compatible **ViGEmBus** driver installation. The driver is a separate kernel component and is not silently installed by VYRON. Review the driver source and installer prompts before approving installation.

## System requirements

- Windows 10 or Windows 11, 64-bit
- A supported HID gamepad
- ViGEmBus for virtual Xbox controller output
- Python 3.10+ only when running from source

The packaged Windows executable includes the Python runtime and application dependencies.

## Run from source

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

## Build

Build the standalone executable on Windows:

```powershell
python -m pip install -r requirements.txt
python -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean VYRON.spec
```

Build the Windows setup wizard:

1. Install [Inno Setup 6](https://jrsoftware.org/isinfo.php).
2. Run `build-installer.bat`.
3. Find the installer in `installer/`.

GitHub Actions also builds the Windows executable, portable package and setup wizard. A version tag triggers a GitHub Release.

## Project structure

```text
VYRON/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/
├── docs/
│   └── images/
├── tests/
├── vyron/
│   ├── backends/
│   ├── controllers/
│   ├── core/
│   ├── effects/
│   ├── resources/
│   └── ui/
├── LICENSE
├── README.md
├── VYRON.iss
├── VYRON.spec
├── build.bat
└── build-installer.bat
```

## Contributing

Contributions, bug reports and feature ideas are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

For controller issues, include:
- Windows version
- VYRON version
- Controller model
- USB or Bluetooth connection
- Reproduction steps and relevant logs

Do not publish personal information, device serial numbers, passwords or tokens.

## Security and third-party components

VYRON does not silently install kernel drivers. Third-party components and notices are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

VYRON is licensed under the [MIT License](LICENSE).
