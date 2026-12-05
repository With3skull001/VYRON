# VYRON v0.6 Alpha 2 – Code Audit

## Scope

Reviewed the source project supplied in `WinRAR ZIP archive (neu)(3).zip`: HID discovery and reading, DualShock/Battletron report decoding, RGB output/effects, virtual Xbox backend, physical-to-XInput routing, deadzones, profiles, settings, dashboard, tray/startup/close behavior, packaging files, and existing tests.

This is a source-level audit. The build/runtime environment used for this review did not have PySide6 or hidapi installed, so a real Windows GUI, Bluetooth HID device, ViGEmBus driver, tray integration, registry startup, and game test could not be exercised here.

## Fixed in this audit build

1. **Profile name collisions**
   - Saving a profile whose name already exists now asks whether to overwrite it, save a numbered copy (`Name 1`, then `Name 2`, etc.), or cancel.
   - The same rule is applied to profile imports.
   - Name matching is case-insensitive, matching Windows filesystem behavior.
   - Profile names preserve Unicode letters, reject Windows reserved device names, and number generation handles long names.
   - Profile JSON and settings JSON writes are atomic to reduce the risk of partially written files.

2. **Shared settings state**
   - The Virtual Controller page previously created its own `SettingsManager` while MainWindow and Settings used another instance. A deadzone adjustment could therefore write an older snapshot over newer settings such as the last profile.
   - The app now passes the same settings manager instance to Virtual Controller, Profiles, and Settings.

3. **Stuck virtual inputs after disconnect/switch**
   - Disconnecting or changing the physical controller now sends a neutral Xbox report to the virtual device and stops the old input reader.
   - The controller manager emits a disconnect transition even if closing the HID handle raises an exception.
   - HID connection setup now closes a partially opened handle if initialization fails.

4. **RGB brightness consistency**
   - Previously most animated effects applied brightness in `AnimationEngine`, then RGB Studio multiplied brightness a second time. Static, Strobe, and Police followed a different path.
   - Brightness is now applied centrally in the effect engine exactly once. Preview and actual LED output use the same generated color.

5. **Dashboard/effect state**
   - Selecting an effect without applying it no longer falsely updates the Dashboard's active-effect status.
   - Applying an effect updates the Dashboard; LED Off and physical disconnect are reflected too.
   - An already-applied effect is queued on physical disconnect and resumed after reconnect. Choosing LED Off cancels that pending resume.

6. **Small reliability/cleanup fixes**
   - Packaged icon lookup now points to the actual `vyron/resources` directory.
   - Removed an unused extra settings-manager instance from `main.py`.
   - Removed a no-op loop from Input Tester.
   - Settings types and deadzone ranges are sanitized when loading persisted JSON.
   - Profile deletion clears the remembered auto-load profile when it was the deleted profile.

## Confirmed limitation: Mapping Studio

In the supplied source, `ButtonMappingPage` currently exposes a dropdown with `Default`, `Shooter`, `Racing`, and `Custom`. It stores the selected preset in a profile, but **does not currently change live controller mapping**. `VirtualControllerPage.handle_physical_report()` calls `map_report()` without a selected mapping, and `map_report()` therefore uses `DEFAULT_MAPPING` every time.

So the current Mapping Studio is only a preset-selection placeholder. It does not yet provide per-button remapping, and Shooter/Racing/Custom do not currently have distinct live mappings. This audit makes that limitation explicit in the UI rather than implying the selection is already active. The intended full feature should let the user map each physical button to an Xbox control, apply it to the virtual XInput output, and persist the custom table in profiles. This does not require remapping every Windows device globally; VYRON can remap its own virtual output.

## Remaining known limitations / follow-up candidates

- **HID scan is synchronous:** the detector probes each candidate HID endpoint for up to 300 ms on the UI thread. Machines with many matching HID interfaces may pause briefly during scans/startup. A worker-thread scan would improve responsiveness.
- **Auto-connect path fallback:** VYRON first tries the previously saved HID path, then falls back to VID/PID/product name only when it can identify a unique candidate. If Windows changes the path and multiple identical DS4-compatible endpoints are present, VYRON deliberately avoids guessing; the user may need to select the endpoint again.
- **Legacy data directory:** settings and profiles remain under `%APPDATA%\\ControllerRGB` (or the home-directory fallback) to preserve existing user data. The directory name is legacy, not the current app branding.
- **Controller coverage:** the input decoder accepts the observed DS4-compatible `0x01` report and Sony DS4 Bluetooth `0x11` report layouts. RGB output uses the verified DS4 Bluetooth output report. Other controllers are not automatically guaranteed to support these report formats or RGB output.
- **Effects:** `Color Flow` and `Rainbow` currently generate the same hue-cycle behavior; they are separate labels but not yet distinct algorithms.
- **Settings corruption:** malformed settings JSON falls back to defaults. A backup/recovery UI for malformed settings is not implemented.
- **ViGEmBus dependency:** the virtual Xbox output still requires the separate ViGEmBus driver to be installed on Windows.

## Automated checks run

- Python `compileall`: passed for application and test sources.
- Pytest: **23 tests passed**.
  - Mapping/deadzone conversion
  - DS4-compatible and Sony Bluetooth input report decoding
  - ViGEm report composition (mock backend)
  - Profile validation, duplicate prevention, overwrite, case-insensitive name matching, numbered names, and Unicode names
  - RGB brightness behavior

The environment did not contain PySide6, so the pure input-decoder unit tests were run with a minimal `PySide6.QtCore` shim; this does not count as a GUI test.

## Recommended next development item

Implement the real Mapping Studio (editable physical-button-to-Xbox-control table) and connect it to `map_report()` and the profile schema. Then add GUI-level tests for profile conflict dialogs, startup profile restoration, and tray behavior on Windows.
