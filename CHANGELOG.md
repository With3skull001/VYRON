## v1.0.2 Beta – Public beta release preparation
- Added public repository documentation, MIT license references, installer build instructions and GitHub Actions release automation.
- Added VYRON brand artwork to the README; actual application screenshots are intentionally reserved for verified captures from a running build.

## v1.0.2 Beta – UI polish
- Increased VYRON wordmark glitch intensity and frequency while preserving a readable white core.
- Removed inherited dark label backgrounds with an explicit transparent QLabel style.
- Updated visible application/build version labels to v1.0.2 Beta.

## VYRON UI redesign
- Unified dark midnight palette with violet/cyan accents and refined cards, controls, and navigation.
- Added brief page-transition fade animation.
- Added a custom VYRON wordmark with short, intermittent chromatic glitch bursts.
- Added consistent content padding around all pages; Mapping Studio no longer double-pads itself.
- Kept animations lightweight and event-driven; controller/HID and RGB worker paths are unchanged.

## Mapping Studio implementation
- Replaced the preset-only placeholder with editable physical-to-XInput button and D-pad mapping.
- Added left/right Y inversion and L2/R2 trigger swap options.
- Shooter and Racing presets now provide distinct starting layouts; every control remains editable.
- Applied mapping live through the virtual-controller report router.
- Profile save/load persists the full mapping configuration.
- Fixed main.py start-minimized settings reference to use window.settings.
- Added seven focused mapping-engine tests.

## Mapping Studio implementation
- Replaced the preset-only placeholder with editable physical-to-XInput button and D-pad mapping.
- Added left/right Y inversion and L2/R2 swap options.
- Applied mapping live through the virtual-controller report router.
- Profile save/load now persists the full mapping configuration.
- Fixed main.py start-minimized settings reference to use window.settings.

## Full audit and reliability fixes
- Profile saving now asks before replacing an existing name; the user can overwrite, save a numbered copy (Name 1, Name 2, ...), or cancel. Case-only duplicates are detected too.
- Profile imports use the same conflict flow; profile/settings writes are atomic.
- Profile names preserve Unicode letters, reject Windows reserved device names, and use safe numbered-name generation.
- Virtual Controller now shares the MainWindow SettingsManager; slider changes can no longer overwrite a stale settings snapshot.
- Physical disconnect/device switching sends a neutral virtual report to prevent stuck virtual buttons.
- RGB brightness is applied once and consistently across Static, Fire, Police, Strobe, Rainbow, Breathing, Pulse and Random.
- Dashboard effect status now follows applied hardware state (including Off/Disconnected), not merely the selected combo-box item.
- Active RGB effects are queued and resumed after physical-controller reconnection.
- Fixed packaged resource icon lookup and removed a redundant settings-manager instance at app startup.
- This earlier audit note was superseded by the completed Mapping Studio implementation documented above: live remapping is now applied through the virtual-controller input router.

## Profile auto-load fix
- Fixed the PySide6 QListWidget.findItems call in profile refresh: use Qt.MatchFlag.MatchExactly instead of integer 0.
- This removes the exception that stopped startup profile auto-load before load_profile() was reached.

## RGB profile auto-apply fix
- Loaded RGB profile settings are applied after UI values settle.
- If the physical controller is not connected yet, RGB application is queued and applied immediately after HID connection.

## Tray icon and profile auto-load
- Added a generated VYRON gradient-V tray icon fallback and tooltip.
- Tray left-click/double-click opens the main window; right-click offers Open and Exit.
- Added Settings option to automatically load the last active profile at startup.
- The last active profile is remembered whenever a profile is loaded manually.

## Close behavior fix
- Closing the main window now follows the `minimize_to_tray` setting exactly.
- When enabled and the system tray is available, VYRON hides to the tray and stays running.
- When disabled (or no tray is available), VYRON performs cleanup and exits the Qt event loop.

# VYRON v0.6 Alpha 1

- Rebranded the application shell to VYRON – Controller Engine.
- Added initial VYRON SVG, PNG and ICO app icon assets.
- Added isolated ViGEmClient-based Xbox 360 virtual controller backend.
- Added a Virtual Controller page with connect/disconnect and manual button/stick test controls.
- Added initial normalized physical-input to XInput mapping functions.
- Carried forward the known-good v0.5.2 HID input and RGB code without changing its report format.

## Not yet included

- Automatic physical controller -> virtual Xbox live routing.
- Dynamic physical device switching while keeping the virtual target active.
- Full mapping editor and persistent mapping profiles.
- HidHide integration.
- End-user installer.
- Windows hardware validation with ViGEmBus 1.22.0.

## v0.6 Alpha 2 – XInput backend refactor
- Replaced VYRON's handwritten ViGEmClient ctypes binding with the established `vgamepad` API wrapper.
- Full report updates now rebuild state (`reset`, set buttons/triggers/sticks, `update`) through the wrapper.
- PyInstaller spec collects vgamepad modules and bundled native binaries.
- Build no longer downloads a separate ViGEmClient.dll; ViGEmBus driver remains separately installed.
- Added mocked backend tests for button, Guide, trigger, and stick report composition.


## v0.6 Alpha 2 – Input Routing Fix
- Connected decoded physical HID reports from Input Tester to the virtual Xbox 360 backend.
- Physical DualShock 4 Bluetooth (0x11) and DS4-compatible (0x01) reports now pass through the existing mapping engine when the virtual controller is connected.
- The virtual controller remains a single persistent output device; disconnecting it stops routing.

## v0.6 Alpha 2 – Stick Deadzone Update
- Added independent radial deadzone controls for the left and right sticks (0–30%).
- Default deadzone is 8% per stick to suppress the measured right-stick idle offset.
- Deadzone values are persisted in VYRON settings and applied before XInput conversion.
- Remaining stick range is rescaled so full deflection still reaches full output.

## v0.6 Alpha 2 – Profile System
- Replaced the placeholder profile screen with functional save, load, delete, import and export actions.
- Profiles now store RGB effect/color/speed/brightness, left and right stick deadzones, and the selected mapping preset.
- Added profile schema validation and versioning to reject malformed imports safely.
- Connected the Profiles page to the live RGB, Virtual Controller and Mapping Studio pages.


## Settings and profile application fix
- Profile loading now applies RGB settings immediately to the connected HID controller.
- Implemented Windows login startup registration.
- Implemented start-minimized behavior and a system-tray menu.
- Implemented minimize-on-close without terminating controller services.
- Persisted the last selected HID endpoint and implemented auto-connect on startup, including the input reader and virtual XInput controller.
- Added safe handling when the previous controller endpoint is no longer available.
\n## Dashboard preview correction\n- Fixed vertical stick preview direction to match HID axis convention (up is negative Y).\n- Refined controller silhouette proportions.\n- Made the glitch enabled setting authoritative even if disabled during a glitch frame.\n- Increased page transition visibility and tied duration to animation speed.\n
## Dashboard analog-stick indicators
- Replaced unused blank space in the dashboard button panel with two live circular stick indicators.
- Both indicators show X/Y values and live stick displacement from the same HID reports as the Input Tester.
\n## Input latency and D-pad dashboard update\n- Added a live four-way D-pad indicator with diagonal direction highlighting.\n- Coalesced dashboard visual updates to 30 Hz and standalone Input Tester visual updates to 60 Hz while preserving every report for virtual-controller routing.\n- Connected virtual-controller routing before dashboard presentation work.\n- Avoided redundant button label/style updates when button state is unchanged.\n\n## Joystick indicator target fix\n- Fixed dashboard report handler to update the two StickIndicator widgets owned by LiveInputTester, rather than looking for them on DashboardPage.\n\n## Joystick vertical direction fix\n- Corrected the stick indicator screen-coordinate conversion: negative HID Y now moves the dot upward, matching the decoder's axis convention.\n\n## Dashboard trigger style match\n- Changed dashboard L2/R2 trigger containers to the same QGroupBox and QVBoxLayout structure used by the standalone Input Tester.\n- Matched the QProgressBar range, default text visibility, value format, and global stylesheet behavior.\n