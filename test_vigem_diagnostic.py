
import time
import ctypes
import vgamepad as vg
import vgamepad.win.vigem_client as vcli

print("=== VYRON ViGEm Diagnostic ===")

gamepad = vg.VX360Gamepad()

print("Controller attached:", vcli.vigem_target_is_attached(gamepad._devicep))
print("Device type:", gamepad.get_type())
print("Device index:", gamepad.get_index())

print("\nSende Xbox-360-Report...")

gamepad.press_button(
    button=vg.XUSB_BUTTON.XUSB_GAMEPAD_A
)

gamepad.left_joystick(
    x_value=32767,
    y_value=0
)

report = gamepad.report

print("Report:", bytes(report))
print("Report size:", ctypes.sizeof(report))

for i in range(10):
    result = vcli.vigem_target_x360_update(
        gamepad._busp,
        gamepad._devicep,
        report
    )

    print(f"Update {i + 1}: 0x{result:08X}")

    time.sleep(0.5)

print("\nTest beendet. Controller bleibt bis zum Beenden verbunden.")
input("ENTER zum Beenden...")
sssss