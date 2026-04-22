# Emojoy

Global hotkey emoji picker. Scroll Lock to summon 700+ emojis.

![Status](https://img.shields.io/badge/status-95%25-yellow)
![Platform](https://img.shields.io/badge/platform-Windows-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## What It Does

Press **Scroll Lock** to open a floating emoji picker. Click an emoji to copy it to clipboard.

**Categories:**
- Smileys & Faces
- Gestures & Body
- People
- Animals
- Nature & Weather
- Food & Drink
- Activities & Sports
- Travel & Places
- Objects
- Symbols
- Flags

**Features:**
- 700+ emojis organized by category
- Search by keyword
- Multiple themes (terminal, classic, midnight)
- System tray icon
- Configurable hotkey

## Installation

```bash
pip install pyperclip pystray pillow pynput
python emojoy.pyw
```

Or use the silent launcher:
```
run-emojoy.vbs
```

## Configuration

Config stored at `~/.emojoy/config.json`:

```json
{
  "hotkey": {"type": "special", "key": "scroll_lock", "vk": 145},
  "theme": "terminal"
}
```

## Status

**95% Complete**

### The One Problem

Emojis display as **monochrome/terminal style** instead of color. This appears to be a tkinter font rendering issue - the same emojis display in color in PowerShell.

Likely fix: Use a font that supports color emoji (Segoe UI Emoji on Windows) or switch to a different rendering approach.

### Otherwise Done

Everything else works:
- Hotkey summons the picker
- Categories work
- Search works
- Click to copy works
- Themes work
- It's genuinely usable, just ugly

## Requirements

- Windows
- Python 3.8+
- `pyperclip`
- `pystray`
- `pillow`
- `pynput`

## License

MIT
