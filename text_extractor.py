"""
Text Extractor Module

This module provides functionality for extracting text from screen areas using OCR.
It's designed to work with the area selector to read text from selected regions.
"""

import tkinter as tk
from typing import Optional, Tuple
import pytesseract
from PIL import Image, ImageGrab, ImageTk
import io


class TextExtractor:
	"""Handles text extraction from screen areas using OCR"""
	
	def __init__(self):
		"""Initialize the TextExtractor"""
		self.last_extracted_text = ""
		self.last_screenshot = None
		
	def extract_text_from_area(self, area: Tuple[int, int, int, int]) -> str:
		"""
		Extract text from a specified screen area using OCR.
		
		Args:
			area: Tuple of (left, top, right, bottom) coordinates
			
		Returns:
			Extracted text as a string
		"""
		try:
			left, top, right, bottom = area
			
			# Capture the screen area
			screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
			
			self.last_screenshot = screenshot.copy()
			# Convert to grayscale for better OCR
			screenshot = screenshot.convert('L')

			# Use pytesseract to extract text
			# Configure tesseract for better accuracy with small text
			custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?;:()[]{}"\' '
			
			extracted_text = pytesseract.image_to_string(screenshot, config=custom_config)
			print("extracted_text:", extracted_text)
			# Clean up the text
			cleaned_text = self._clean_extracted_text(extracted_text)
			
			self.last_extracted_text = cleaned_text
			return cleaned_text
			
		except Exception as e:
			error_msg = f"Error extracting text: {str(e)}"
			self.last_extracted_text = error_msg
			return error_msg
	
	def _clean_extracted_text(self, text: str) -> str:
		"""
		Clean and format the extracted text.
		
		Args:
			text: Raw extracted text
			
		Returns:
			Cleaned text
		"""
		if not text:
			return "No text detected"
		
		# Remove excessive whitespace and normalize line breaks
		lines = [line.strip() for line in text.split('\n') if line.strip()]
		
		# Join lines with proper spacing
		cleaned = '\n'.join(lines)
		
		# Remove any remaining excessive whitespace
		cleaned = ' '.join(cleaned.split())
		
		return cleaned if cleaned else "No readable text found"
	
	def get_last_extracted_text(self) -> str:
		"""
		Get the last extracted text.
		
		Returns:
			The last extracted text
		"""
		return self.last_extracted_text
	
	def is_tesseract_available(self) -> bool:
		"""
		Check if Tesseract OCR is available on the system.
		
		Returns:
			True if Tesseract is available, False otherwise
		"""
		try:
			pytesseract.get_tesseract_version()
			return True
		except Exception:
			return False
	def get_last_screenshot(self) -> Optional[Image.Image]:
		"""
		Get the last captured screenshot.
		
		Returns:
			The last screenshot as PIL Image, or None if no screenshot captured
		"""
		return self.last_screenshot