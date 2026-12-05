# VYRON Windows Installer build

This project now includes an Inno Setup 6 installer definition.

## Build
- Run `build-installer.bat` on Windows x64.
- It first runs the existing PyInstaller build (`build.bat`).
- It then compiles `VYRON.iss` with Inno Setup 6.
- Output: `installer\VYRON_Setup_v1.0.2.exe`.

## Included installer behavior
- Installs `dist\VYRON.exe` under Program Files.
- Adds Start Menu shortcuts and an optional desktop shortcut.
- Offers to launch VYRON after installation.
- Keeps `%APPDATA%\VYRON` settings and profiles on uninstall.

## Driver dependency
ViGEmBus is a separate kernel driver dependency. This installer deliberately does not bundle or silently install it. Install a compatible ViGEmBus release separately with explicit administrator approval.
