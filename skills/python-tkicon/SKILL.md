---
name: python-tkicon
description: >
  Add a custom icon to any Python Tkinter application. Use this skill whenever
  the user is working on a Python/Tkinter app and wants to add an app icon,
  window icon, or taskbar icon. Also trigger when the user says "add an icon",
  "set the window icon", "our app needs an icon", or asks how to make the
  Python app look more professional. The skill covers the full workflow:
  suggesting an icon design, generating a draft using only C64 palette colors,
  launching an in-chat pixel editor for refinement, stripping PNG metadata,
  and integrating the final base64 icon string into the Python code using the
  standard template. Trigger this skill even if the user just says "let's add
  an icon" without further detail.
---

# Python Tkinter Icon Skill

Adds a properly integrated app icon to any Python Tkinter project.
Covers design → pixel editing → PNG stripping → code integration.

---

## Workflow Overview

```
1. Suggest design  →  2. Generate draft (C64 colors only)
→  3. Show editor  →  4. User edits / accepts
→  5. Strip PNG    →  6. Integrate into code
```

---

## Step 1 — Suggest a Design

Based on the project context, propose an icon concept. Keep it simple — 16×16
pixels cannot show detail. Good patterns:

- Single bold letter in a circle or rounded rectangle
- A simple recognisable object (plug, grid, floppy disk)
- Initials (1–2 chars) on a solid background

**Always propose colors from the C64 palette** (see below). This is critical:
the built-in pixel editor only shows C64 colors easily, and it makes the icon
editable without friction.

Example proposal:
> "Since this is a network monitor, I suggest a yellow circle with a dark-blue
> lightning bolt. Want me to generate that, or something different?"

Wait for confirmation or ask the user to refine before generating.

---

## Step 2 — Generate the Icon Draft (Python/Pillow)

Use only C64 palette colors. Place pixels manually for crispness — do NOT use
anti-aliasing or font rendering (they smear at 16×16).

### C64 Palette (hex)
```
#000000  #ffffff  #813338  #75cec8
#8e3c97  #56ac4d  #2e2c9b  #edf171
#8e5029  #553800  #c46c71  #4a4a4a
#7b7b7b  #a9ff9f  #706deb  #b2b2b2
```

### Generation pattern
```python
from PIL import Image, ImageDraw
import struct, io, base64

img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Example: yellow circle
draw.ellipse([1, 1, 14, 14], fill=(237, 241, 113, 255))

# Place letter/symbol pixels manually using img.load()
px = img.load()
DARK_BLUE = (46, 44, 155, 255)
# ... set px[x, y] = DARK_BLUE for each pixel of the letter

# Strip metadata (keep only IHDR, IDAT, IEND)
buf = io.BytesIO()
img.save(buf, format='PNG', optimize=True)
data = buf.getvalue()
out = bytearray(data[:8])
pos = 8
while pos < len(data):
    length = struct.unpack('>I', data[pos:pos+4])[0]
    ctype = data[pos+4:pos+8].decode('ascii')
    if ctype in ('IHDR', 'IDAT', 'IEND'):
        out += data[pos:pos+12+length]
    pos += 12 + length

b64 = base64.b64encode(bytes(out)).decode()
print(b64)
```

Run this in bash_tool and capture the base64 output.

---

## Step 3 — Show the Icon Editor

Present the pixel editor to the user by reading the HTML file and injecting the
generated base64 string into it:

```python
# Read the editor template
with open('/mnt/skills/user/python-tkicon/assets/icon_editor.html', 'r') as f:
    html = f.read()

# Inject the generated icon as the startup image
html = html.replace(
    'const INIT_B64="iVBORw0KGgo',   # find the existing INIT_B64 value start
    f'const INIT_B64="{b64[:20]}',    # replace with generated icon
)
# Better: use a full replace of the INIT_B64 line
import re
html = re.sub(
    r'const INIT_B64="[^"]*"',
    f'const INIT_B64="{b64}"',
    html
)

# Save to outputs so user can open it
with open('/mnt/user-data/outputs/icon_editor.html', 'w') as f:
    f.write(html)
```

Then present_files(['icon_editor.html']) and tell the user:

> "Here's the pixel editor pre-loaded with your icon draft. Edit as needed,
> then copy the base64 string from the text box and paste it back here."

### Editor controls (brief reference for the user)
- **Left-click / drag** — paint selected color
- **Right-click** — erase (transparent)
- **Fill button** — flood fill
- **Arrow buttons / keyboard arrows** — shift image (wraps)
- **Ctrl+Z** — undo last step
- **Grid** — toggle pixel grid (on by default)
- **Base64 PNG box** — live output; paste here to load an icon
- **"Icon at target size, click to save"** — downloads the 16×16 PNG

---

## Step 4 — Receive the Edited Icon

The user pastes the base64 string back into chat. Accept it and proceed.
If the user says "keep as is" or "looks good", use the draft base64 directly.

Optionally strip metadata again to be safe (the editor's canvas output is
already clean, but it doesn't hurt):

```python
import base64, io, struct
from PIL import Image

def strip_png_metadata(b64_string):
    padded = b64_string + '=' * ((4 - len(b64_string) % 4) % 4)
    data = base64.b64decode(padded)
    # Re-save through Pillow to normalise, then strip chunks
    img = Image.open(io.BytesIO(data))
    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=True)
    raw = buf.getvalue()
    out = bytearray(raw[:8])
    pos = 8
    while pos < len(raw):
        length = struct.unpack('>I', raw[pos:pos+4])[0]
        ctype = raw[pos+4:pos+8].decode('ascii')
        if ctype in ('IHDR', 'IDAT', 'IEND'):
            out += raw[pos:pos+12+length]
        pos += 12 + length
    return base64.b64encode(bytes(out)).decode()
```

---

## Step 5 — Integrate into the Python App

Insert the following code into the user's main Python file. See
`assets/icon_setup_template.py` for the full annotated version.

### What to add at module level (top of main file)

```python
import sys, os, base64, io
from PIL import Image, ImageTk

# App icon — 16x16 PNG, base64-encoded, metadata-stripped
icon_base64 = "PASTE_FINAL_BASE64_HERE"

_icon_photo = None  # module-level ref prevents garbage collection


def create_icon_from_base64(b64):
    padded = b64 + '=' * ((4 - len(b64) % 4) % 4)
    return ImageTk.PhotoImage(Image.open(io.BytesIO(base64.b64decode(padded))))


def set_windows_taskbar_icon(b64, app_id):
    if not sys.platform.startswith('win'):
        return None
    import ctypes, tempfile
    padded = b64 + '=' * ((4 - len(b64) % 4) % 4)
    with tempfile.NamedTemporaryFile(suffix='.ico', delete=False) as tmp:
        tmp.write(base64.b64decode(padded))
        path = tmp.name
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    return path


def set_app_icon(root, app_id='MyApp.App.1.0'):
    """Call immediately after creating the root Tk window, before mainloop()."""
    global _icon_photo
    _icon_photo = create_icon_from_base64(icon_base64)
    root.iconphoto(True, _icon_photo)
    return set_windows_taskbar_icon(icon_base64, app_id)
```

### What to add in main()

```python
def main():
    root = tk.Tk()                          # or TkinterDnD.Tk() etc.
    temp_icon = set_app_icon(root, app_id='YourApp.App.1.0')
    # ... rest of your setup ...
    root.mainloop()
    # Cleanup Windows temp file
    if temp_icon and sys.platform.startswith('win'):
        try:
            os.unlink(temp_icon)
        except OSError:
            pass
```

### app_id convention
Use reverse-domain style: `'CompanyOrAuthor.AppName.Version'`
Example: `'VCC.Charcraft64.1.0'`

### Dependency
```
pip install pillow
```

---

## Notes & Gotchas

| Issue | Cause | Fix |
|-------|-------|-----|
| Icon shows but taskbar still shows Python logo | Missing AppUserModelID | Ensure `set_windows_taskbar_icon` is called |
| `_icon_photo` garbage collected, icon disappears | Local variable | Always keep the module-level `_icon_photo` reference |
| PNG is 3–5 KB | Editor saved with ICC profile | Re-strip with `strip_png_metadata()` above |
| Icon blurry at 32×32 taskbar size | Upscaling a 16×16 PNG | Acceptable; use 32×32 source if crispness matters |
| `tempfile.mktemp()` deprecation warning | Old code pattern | Use `NamedTemporaryFile(delete=False)` — already in template |

---

## Default Placeholder Icon

If you need a quick generic icon before the user has provided any design input,
use this base64 (yellow circle, dark blue 'A', C64 colors, 174 bytes):

```
iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAdUlEQVR42mNgoBAw4pJ4+7HwPzJf
mL+fkSgD0DWiA3SDmEjRjE0NEz7NjtZaBA1hwmWTo7UWw/6j13AagmIAuu0wzQwMDDgNgelhwecC
YgBOA2AuIGQYE9USEjFRiC09UOwCJkJJlVBqZCImveNTQ3FmohgAAPpRNKtDJtoRAAAAAElFTkSu
QmCC
```

(Strip whitespace/newlines before use — shown wrapped here for readability.)

---

## Assets

- `assets/icon_editor.html` — standalone pixel editor, open in any browser
- `assets/icon_setup_template.py` — full annotated Python template
