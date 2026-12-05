
import time
import vgamepad as vg

print("vgamepad geladen von:", vg.__file__)

gamepad = vg.VX360Gamepad()

print("Controller erstellt.")
print("Sende dauerhaft Eingaben...")

try:
    while True:
        gamepad.press_button(
            button=vg.XUSB_BUTTON.XUSB_GAMEPAD_A
        )
        gamepad.left_joystick(
            x_value=32767,
            y_value=0
        )
        gamepad.update()
        time.sleep(0.02)

except KeyboardInterrupt:
    print("Beende Test...")
    gamepad.reset()
    gamepad.update()
