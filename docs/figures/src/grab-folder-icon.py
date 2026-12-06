"""Extract the Windows folder icon at 256 px (with alpha) from imageres.dll.
Usage: python grab-folder-icon.py 3 folder-icon.png  (needs pywin32)"""
import ctypes, sys
from ctypes import wintypes
import win32gui, win32ui, win32con
from PIL import Image

def grab(dll, index, size, out):
    hicon = wintypes.HICON(); iid = wintypes.UINT()
    n = ctypes.windll.user32.PrivateExtractIconsW(dll, index, size, size, ctypes.byref(hicon), ctypes.byref(iid), 1, 0)
    if n != 1: raise SystemExit(f"no icon {index}")
    hdc = win32ui.CreateDCFromHandle(win32gui.GetDC(0)); mem = hdc.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap(); bmp.CreateCompatibleBitmap(hdc, size, size); mem.SelectObject(bmp)
    win32gui.DrawIconEx(mem.GetHandleOutput(), 0, 0, hicon.value, size, size, 0, None, win32con.DI_NORMAL)
    info = bmp.GetInfo(); raw = bmp.GetBitmapBits(True)
    img = Image.frombuffer("RGBA", (info["bmWidth"], info["bmHeight"]), raw, "raw", "BGRA", 0, 1)
    img.save(out); win32gui.DestroyIcon(hicon.value)
    print(out, img.getbbox(), img.getextrema()[3])

grab(r"C:\Windows\System32\imageres.dll", int(sys.argv[1]), 256, sys.argv[2])
