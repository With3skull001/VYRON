
import ctypes
import time

xinput = ctypes.WinDLL("xinput1_4.dll")

class Gamepad(ctypes.Structure):
    _fields_ = [
        ("buttons", ctypes.c_ushort),
        ("lt", ctypes.c_ubyte),
        ("rt", ctypes.c_ubyte),
        ("lx", ctypes.c_short),
        ("ly", ctypes.c_short),
        ("rx", ctypes.c_short),
        ("ry", ctypes.c_short),
    ]

class State(ctypes.Structure):
    _fields_ = [
        ("packet", ctypes.c_ulong),
        ("gamepad", Gamepad),
    ]

states = [State() for _ in range(4)]

while True:
    for i, state in enumerate(states):
        result = xinput.XInputGetState(i, ctypes.byref(state))
        if result == 0:
            p = state.gamepad
            print(f"Index {i}: Buttons={p.buttons:04X}, LX={p.lx}, LY={p.ly}")
    time.sleep(0.5)
