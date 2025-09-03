# OCR Setup Guide

This application uses Tesseract OCR to extract text from screen areas. Follow these steps to set it up:

## Windows Installation

### Option 1: Using pip (Recommended)
```bash
pip install pytesseract
pip install Pillow
```

### Option 2: Manual Tesseract Installation
1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install the downloaded executable
3. Add Tesseract to your system PATH, or set the path in the code

### Option 3: Using Chocolatey
```bash
choco install tesseract
```

## Linux Installation

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install tesseract-ocr
pip install pytesseract Pillow
```

### CentOS/RHEL
```bash
sudo yum install tesseract
pip install pytesseract Pillow
```

## macOS Installation

### Using Homebrew
```bash
brew install tesseract
pip install pytesseract Pillow
```

## Verification

After installation, you can verify Tesseract is working by running:
```python
import pytesseract
print(pytesseract.get_tesseract_version())
```

## Troubleshooting

### Common Issues:
1. **"TesseractNotFoundError"**: Tesseract is not installed or not in PATH
2. **Poor OCR accuracy**: Try adjusting the image preprocessing or OCR configuration
3. **Slow performance**: OCR can be slow on large areas - try selecting smaller regions

### Tips for Better OCR Results:
- Select areas with high contrast text
- Avoid areas with complex backgrounds
- Ensure text is clearly visible and not too small
- Try different lighting conditions if possible
