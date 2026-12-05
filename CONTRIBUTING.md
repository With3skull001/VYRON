# Contributing to VYRON

Thanks for your interest in improving VYRON.

## Before opening an issue
- Check whether the issue already exists.
- Include your Windows version and VYRON version.
- Include the exact controller model and whether it is connected over USB or Bluetooth.
- Add relevant logs and clear reproduction steps.
- Never post passwords, tokens, personal data or controller serial numbers.

## Pull requests
1. Fork the repository and create a focused branch.
2. Keep changes scoped; avoid unrelated formatting or refactors.
3. Add or update tests when behavior changes.
4. Run the test suite:
   ```powershell
   python -m pytest -q
   ```
5. Explain what changed, why it changed and how it was tested.

## Hardware-sensitive code
Do not change the established Bluetooth RGB report layout, CRC calculation or HID report offsets without device-specific evidence and regression tests. Do not add silent kernel-driver installation.

## Code style
- Prefer clear names and small functions.
- Keep UI work in `vyron/ui/`, controller logic in `vyron/core/` and backend code in `vyron/backends/`.
- Avoid committing generated build output, virtual environments or local settings.
