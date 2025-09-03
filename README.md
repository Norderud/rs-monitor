# Text Monitor

A desktop application for extracting text from screen areas using OCR (Optical Character Recognition).

## Features

- **Screen Area Selection**: Select any rectangular area on your screen
- **Text Extraction**: Extract text from the selected area using Tesseract OCR
- **Text Display**: View extracted text in a scrollable interface
- **Cross-platform**: Works on Windows, macOS, and Linux

## Requirements

- Python 3.9+
- Tesseract OCR (see OCR_SETUP.md for installation instructions)

## Install

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
# or: source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

## Run

```bash
python text_monitor.py
```

## Usage

1. **Select Screen Area**: Click "Select Screen Area" and drag to select the region you want to monitor
2. **Extract Text**: Click "Extract Text" to read text from the selected area
3. **View Results**: The extracted text appears in the "Extracted Text" section
4. **Clear Text**: Use "Clear Text" to remove the displayed text

## Modules

- **`text_monitor.py`**: Main application
- **`area_selector.py`**: Screen area selection functionality
- **`text_extractor.py`**: OCR text extraction
- **`clicker_engine.py`**: Standalone autoclicker functionality (extracted)

## Notes

- Requires Tesseract OCR to be installed on your system
- OCR accuracy depends on text clarity and contrast
- Works best with high-contrast text on simple backgrounds
