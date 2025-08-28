# Auto Clicker (Tkinter + pynput)

A simple desktop auto-clicker for Windows/macOS/Linux.

- Adjustable clicks per second (CPS)
- Click anywhere on screen after pressing Start
- Press Stop or Escape to stop

## Requirements

- Python 3.9+

## Install

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
# or: source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

## Run

```bash
python autoclicker.py
```

## Usage

1. Enter desired CPS (clicks per second).
2. Press Start. The app will wait for your next mouse click anywhere on screen.
3. After you click, auto-clicking begins at that position.
4. Press Stop or hit Escape to stop.

## Notes

- Global Escape hotkey works even when the window is not focused.
- Uses left mouse button for auto-clicking.
- Cross-platform via `pynput`; on some Linux environments, additional permissions may be required.
