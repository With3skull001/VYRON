# VYRON v1.0.2 Beta

VYRON v1.0.2 Beta is the first public GitHub beta package for the VYRON controller utility.

## Highlights

- Modern dark VYRON interface with violet/cyan accents and animated wordmark.
- Live Input Tester for sticks, triggers, buttons and D-pad.
- RGB Studio with lighting effects for supported controllers.
- Mapping Studio with physical-to-XInput remapping and presets.
- Profile save/load/import/export.
- Virtual Xbox 360 controller output through `vgamepad` and ViGEmBus.
- System tray behavior and startup/profile options.
- Windows setup wizard and portable build.

## Requirements

- Windows 10/11, 64-bit.
- A supported HID controller.
- ViGEmBus for virtual Xbox 360 output.

ViGEmBus is a separate kernel driver dependency and is not silently installed by VYRON.

## Known beta limitations

- Controller compatibility depends on HID report format, connection mode and firmware.
- RGB functionality is limited to supported controller report formats.
- Virtual controller output requires a separately installed compatible ViGEmBus driver.
- This beta has not yet been validated across a broad range of Windows PCs and controller models.

## Downloads

- `VYRON_Setup_v1.0.2.exe` – Windows setup wizard.
- `VYRON_Portable_v1.0.2.zip` – portable application folder.
- `SourceCode_v1.0.2.zip` – source snapshot.
- `SHA256SUMS.txt` – SHA-256 checksums for release files.

## Feedback

Please report reproducible issues through the GitHub issue tracker. Include your Windows version, controller model and USB/Bluetooth connection type.
