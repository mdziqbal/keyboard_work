import ctypes
from ctypes import wintypes
import time
import keyboard
import threading

user32 = ctypes.WinDLL('user32', use_last_error=True)

INPUT_MOUSE    = 0
INPUT_KEYBOARD = 1
INPUT_HARDWARE = 2

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP       = 0x0002
KEYEVENTF_UNICODE     = 0x0004
KEYEVENTF_SCANCODE    = 0x0008

MAPVK_VK_TO_VSC = 0

VK_CONTROL = 0x11
VK_SHIFT   = 0x10
VK_MENU    = 0x12  # This is Alt - NOT VK_ALT, Windows calls it VK_MENU
VK_O       = 0x4F
VK_RETURN  = 0x0D

# ---------- Correct Windows struct definitions ----------

wintypes.ULONGPTR = wintypes.WPARAM

class MOUSEINPUT(ctypes.Structure):
    _fields_ = (("dx",          wintypes.LONG),
                ("dy",          wintypes.LONG),
                ("mouseData",   wintypes.DWORD),
                ("dwFlags",     wintypes.DWORD),
                ("time",        wintypes.DWORD),
                ("dwExtraInfo", wintypes.ULONGPTR))

class KEYBDINPUT(ctypes.Structure):
    _fields_ = (("wVk",         wintypes.WORD),
                ("wScan",       wintypes.WORD),
                ("dwFlags",     wintypes.DWORD),
                ("time",        wintypes.DWORD),
                ("dwExtraInfo", wintypes.ULONGPTR))

    def __init__(self, *args, **kwds):
        super(KEYBDINPUT, self).__init__(*args, **kwds)
        if not self.dwFlags & KEYEVENTF_UNICODE:
            self.wScan = user32.MapVirtualKeyExW(self.wVk,
                                                 MAPVK_VK_TO_VSC, 0)

class HARDWAREINPUT(ctypes.Structure):
    _fields_ = (("uMsg",    wintypes.DWORD),
                ("wParamL", wintypes.WORD),
                ("wParamH", wintypes.WORD))

class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = (("ki", KEYBDINPUT),
                    ("mi", MOUSEINPUT),
                    ("hi", HARDWAREINPUT))
    _anonymous_ = ("_input",)
    _fields_ = (("type",   wintypes.DWORD),
                ("_input", _INPUT))

LPINPUT = ctypes.POINTER(INPUT)

def _check_count(result, func, args):
    if result == 0:
        raise ctypes.WinError(ctypes.get_last_error())
    return args

user32.SendInput.errcheck = _check_count
user32.SendInput.argtypes = (wintypes.UINT, LPINPUT, ctypes.c_int)

# ---------- Key functions ----------

def PressKey(vk):
    x = INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=vk))
    user32.SendInput(1, ctypes.byref(x), ctypes.sizeof(x))

def ReleaseKey(vk):
    x = INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=vk, dwFlags=KEYEVENTF_KEYUP))
    user32.SendInput(1, ctypes.byref(x), ctypes.sizeof(x))

def wait_for_modifier_release():
    for vk in [VK_CONTROL, VK_SHIFT, VK_MENU]:
        start = time.time()
        while time.time() - start < 2.0:
            if not (user32.GetAsyncKeyState(vk) & 0x8000):
                break
            time.sleep(0.01)

# ---------- Macro ----------

def macro_1():
    wait_for_modifier_release()
    time.sleep(0.15)
    # VK_R = 0x52
    VK_F = 0x46
    PressKey(VK_MENU)    # Alt down
    time.sleep(0.05)
    PressKey(VK_F)       # O down
    time.sleep(0.05)
    ReleaseKey(VK_F)     # O up
    time.sleep(0.05)
    ReleaseKey(VK_MENU)  # Alt up//
    time.sleep(0.3)
    
    # PressKey(VK_RETURN)
    # ti//me.sleep(0.05)
    # ReleaseKey(VK_RETURN)//


keyboard.add_hotkey(
    'ctrl+shift+z',
    lambda: threading.Thread(target=macro_1).start(),
    suppress=True
)

print("Macro active. Press ESC to quit.")
keyboard.wait('esc')
