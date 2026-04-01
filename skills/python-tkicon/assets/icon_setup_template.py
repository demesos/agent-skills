"""
icon_setup_template.py
======================
Drop-in icon support for any Python Tkinter application.

USAGE
-----
1. Copy the icon_base64 string, _icon_photo global, and the three functions
   into the top level of your main .py file.
2. Replace icon_base64 with your own base64-encoded, metadata-stripped 16x16 PNG.
3. Call set_app_icon(root, app_id='YourApp.App.1.0') immediately after creating
   the root Tk window and before mainloop().
4. After mainloop() returns, clean up the Windows temp file (see main() below).

DEPENDENCIES
------------
    pip install pillow

HOW THE ICON IS STORED
-----------------------
The icon is a 16x16 RGBA PNG, stripped of all metadata chunks (ICC profile,
EXIF, XMP, etc.) so only IHDR + IDAT + IEND remain. This keeps the base64
string short (~200–700 chars for a typical 16x16 icon).

The stripped PNG is then base64-encoded and stored as a plain string constant
directly in the source file — no external files needed at runtime.

WHY THE MODULE-LEVEL _icon_photo REFERENCE
-------------------------------------------
Tkinter's PhotoImage is garbage-collected when no Python reference exists.
If you assign the result of create_icon_from_base64() to a local variable,
the icon vanishes as soon as that scope exits. The module-level _icon_photo
prevents this.
"""

import sys
import os
import base64
import io
from PIL import Image, ImageTk

# ---------------------------------------------------------------------------
# Replace this string with your own icon's base64 data.
# Use only C64 palette colors when creating the icon so it remains editable
# in the pixel editor. Generate with the icon_editor.html tool.
# Default: yellow circle with dark-blue 'A' (174 bytes stripped)
# ---------------------------------------------------------------------------
icon_base64 = (
    "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAdUlEQVR42mNgoBAw4pJ4+7Hw"
    "PzJfmL+fkSgD0DWiA3SDmEjRjE0NEz7NjtZaBA1hwmWTo7UWw/6j13AagmIAuu0wzQwMDDgN"
    "gelhwecCYgBOA2AuIGQYE9USEjFRiC09UOwCJkJJlVBqZCImveNTQ3FmohgAAPpRNKtDJtoR"
    "AAAAAElFTkSuQmCC"
)

# Module-level reference — prevents Tkinter garbage-collecting the PhotoImage.
_icon_photo = None


def create_icon_from_base64(b64_string):
    """Decode a base64 PNG string and return an ImageTk.PhotoImage.

    Handles missing base64 padding automatically.
    """
    padded = b64_string + '=' * ((4 - len(b64_string) % 4) % 4)
    data = base64.b64decode(padded)
    buf = io.BytesIO(data)
    img = Image.open(buf)
    return ImageTk.PhotoImage(img)


def set_windows_taskbar_icon(b64_string, app_id='MyApp.App.1.0'):
    """Register a Windows AppUserModelID and write icon to a temp .ico file.

    Without the AppUserModelID call, Windows groups the app under the generic
    Python launcher icon in the taskbar instead of showing the custom icon.

    Returns the temp file path (caller must delete it after mainloop exits),
    or None on non-Windows platforms.
    """
    if not sys.platform.startswith('win'):
        return None

    import ctypes
    import tempfile

    padded = b64_string + '=' * ((4 - len(b64_string) % 4) % 4)
    data = base64.b64decode(padded)

    # NamedTemporaryFile with delete=False: atomically creates the file,
    # avoiding the race condition of the deprecated tempfile.mktemp().
    with tempfile.NamedTemporaryFile(suffix='.ico', delete=False) as tmp:
        tmp.write(data)
        temp_path = tmp.name

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    return temp_path


def set_app_icon(root, app_id='MyApp.App.1.0'):
    """Apply the icon to the Tkinter root window and (on Windows) the taskbar.

    Call this immediately after creating the root Tk window, before mainloop().

    Args:
        root:   The root Tk/TkinterDnD window.
        app_id: Reverse-domain app ID string, e.g. 'VCC.Charcraft64.1.0'.
                Shown in Windows taskbar grouping and jump lists.

    Returns:
        Path to the temporary .ico file on Windows, or None elsewhere.
        Pass this to os.unlink() after mainloop() exits.
    """
    global _icon_photo
    _icon_photo = create_icon_from_base64(icon_base64)
    root.iconphoto(True, _icon_photo)
    return set_windows_taskbar_icon(icon_base64, app_id)


# ---------------------------------------------------------------------------
# Minimal usage example — remove when integrating into a real app.
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    import tkinter as tk

    root = tk.Tk()
    root.title("Icon test")

    # Set icon immediately after creating root, before any other setup.
    temp_icon_path = set_app_icon(root, app_id='MyCompany.MyApp.1.0')

    tk.Label(root, text="Icon is set! Check title bar and taskbar.").pack(
        padx=20, pady=20
    )
    root.mainloop()

    # Clean up the Windows temp .ico file.
    if temp_icon_path and sys.platform.startswith('win'):
        try:
            os.unlink(temp_icon_path)
        except OSError:
            pass
