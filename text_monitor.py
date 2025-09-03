"""
Text Monitor Application

This application allows users to select screen areas and extract text from them using OCR.
It's designed for monitoring text content in specific regions of the screen.
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from PIL import ImageTk

from area_selector import AreaSelector
from text_extractor import TextExtractor


class TextMonitorApp:
	"""Main application for text monitoring and extraction"""
	
	def __init__(self, root: tk.Tk) -> None:
		"""Initialize the TextMonitorApp"""
		self.root = root
		self.root.title("Text Monitor")
		self.root.resizable(False, False)

		self.chat_area = None  # tuple[int, int, int, int] | None (left, top, right, bottom)
		
		# Initialize area selector and text extractor
		self.area_selector = AreaSelector(self._on_chat_area_selected)
		self.text_extractor = TextExtractor()

		self._build_ui()
		self.root.protocol("WM_DELETE_WINDOW", self._on_close)

	def _build_ui(self) -> None:
		"""Build the user interface"""
		main = ttk.Frame(self.root, padding=12)
		main.grid(row=0, column=0, sticky="nsew")

		# Chat Area Selection Section
		chat_frame = ttk.LabelFrame(main, text="Screen Area Selection", padding=(10, 5))
		chat_frame.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky="ew")
		
		self.select_chat_btn = ttk.Button(chat_frame, text="Select Screen Area", command=self._select_chat_area)
		self.select_chat_btn.grid(row=0, column=0, sticky="w")
		
		self.chat_area_var = tk.StringVar(value="No area selected")
		self.chat_area_label = ttk.Label(chat_frame, textvariable=self.chat_area_var, foreground="gray")
		self.chat_area_label.grid(row=0, column=1, padx=(10, 0), sticky="w")
		
		self.clear_chat_btn = ttk.Button(chat_frame, text="Clear", command=self._clear_chat_area, state=tk.DISABLED)
		self.clear_chat_btn.grid(row=0, column=2, padx=(10, 0), sticky="w")
		
		# Text extraction controls
		self.extract_text_btn = ttk.Button(chat_frame, text="Extract Text", command=self._extract_text, state=tk.DISABLED)
		self.extract_text_btn.grid(row=1, column=0, pady=(5, 0), sticky="w")
		
		# Status display
		self.status_var = tk.StringVar(value="Ready")
		status_label = ttk.Label(main, textvariable=self.status_var)
		status_label.grid(row=1, column=0, columnspan=2, pady=(10, 0), sticky="w")
		
		# Text Display Section
		text_frame = ttk.LabelFrame(main, text="Extracted Text", padding=(10, 5))
		text_frame.grid(row=2, column=0, columnspan=2, pady=(10, 0), sticky="ew")
		
		# Text display area with scrollbar
		text_container = ttk.Frame(text_frame)
		text_container.grid(row=0, column=0, sticky="nsew")
		
		self.text_display = tk.Text(text_container, height=12, width=60, wrap=tk.WORD, state=tk.DISABLED)
		text_scrollbar = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=self.text_display.yview)
		self.text_display.configure(yscrollcommand=text_scrollbar.set)
		
		self.text_display.grid(row=0, column=0, sticky="nsew")
		text_scrollbar.grid(row=0, column=1, sticky="ns")
		
		# Clear text button
		self.clear_text_btn = ttk.Button(text_frame, text="Clear Text", command=self._clear_extracted_text)
		self.clear_text_btn.grid(row=1, column=0, pady=(5, 0), sticky="w")
		# Add Screenshot Preview Section (after text display section)
		preview_frame = ttk.LabelFrame(main, text="Area Preview (Debug)", padding=(10, 5))
		preview_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0), sticky="ew")
		
		# Screenshot display
		self.screenshot_label = ttk.Label(preview_frame, text="No screenshot captured")
		self.screenshot_label.grid(row=0, column=0, sticky="w")
		
		# Show/Hide preview button
		self.preview_btn = ttk.Button(preview_frame, text="Show Preview", command=self._toggle_preview)
		self.preview_btn.grid(row=1, column=0, pady=(5, 0), sticky="w")
		
		# Preview window reference
		self.preview_window = None
		for i in range(2):
			main.columnconfigure(i, weight=1)
		text_container.columnconfigure(0, weight=1)
		text_frame.columnconfigure(0, weight=1)
		
	def _select_chat_area(self) -> None:
		"""Start the screen area selection process"""
		if self.area_selector.is_selecting:
			messagebox.showinfo("Selection in Progress", "Area selection is already in progress.")
			return
			
		# Minimize the main window to get it out of the way
		self.root.iconify()
		
		# Start area selection
		self.area_selector.start_selection()
		
	def _on_chat_area_selected(self, area: Tuple[int, int, int, int]) -> None:
		"""Callback when screen area is selected"""
		self.chat_area = area
		left, top, right, bottom = area
		width = right - left
		height = bottom - top
		
		# Update UI
		self.chat_area_var.set(f"Area: ({left}, {top}) - ({right}, {bottom}) [{width}x{height}]")
		self.chat_area_label.config(foreground="green")
		self.clear_chat_btn.config(state=tk.NORMAL)
		self.extract_text_btn.config(state=tk.NORMAL)
		
		# Restore the main window
		self.root.deiconify()
		self.root.lift()
		self.root.focus_force()
		
		messagebox.showinfo("Area Selected", f"Screen area selected: {width}x{height} pixels")
		
	def _clear_chat_area(self) -> None:
		"""Clear the selected screen area"""
		self.chat_area = None
		self.chat_area_var.set("No area selected")
		self.chat_area_label.config(foreground="gray")
		self.clear_chat_btn.config(state=tk.DISABLED)
		self.extract_text_btn.config(state=tk.DISABLED)
	
	def _toggle_preview(self) -> None:
		"""Toggle the screenshot preview window"""
		if self.preview_window and self.preview_window.winfo_exists():
			self.preview_window.destroy()
			self.preview_window = None
			self.preview_btn.config(text="Show Preview")
		else:
			self._show_screenshot_preview()
	
	def _show_screenshot_preview(self) -> None:
		screenshot = self.text_extractor.get_last_screenshot()
		if not screenshot:
			messagebox.showinfo("No Screenshot", "No screenshot available. Extract text first.")
			return
		
		# Create preview window
		self.preview_window = tk.Toplevel(self.root)
		self.preview_window.title("Area Preview - Debug")
		self.preview_window.resizable(True, True)
		
		# Convert PIL image to Tkinter format
		display_image = screenshot.copy()
		
		# Scale image if too large (max 800x600)
		max_width, max_height = 800, 600
		if display_image.width > max_width or display_image.height > max_height:
			display_image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
		
		photo = ImageTk.PhotoImage(display_image)
		
		# Create and pack image label
		image_label = ttk.Label(self.preview_window, image=photo)
		image_label.pack(padx=10, pady=10)
		
		# Keep a reference to prevent garbage collection
		image_label.image = photo
		
		# Add info label
		info_text = f"Original size: {screenshot.width}x{screenshot.height} pixels"
		if display_image.size != screenshot.size:
			info_text += f"\nScaled to: {display_image.width}x{display_image.height} pixels"
		
		info_label = ttk.Label(self.preview_window, text=info_text)
		info_label.pack(pady=(0, 10))
		
		# Update button text
		self.preview_btn.config(text="Hide Preview")
		
		# Handle window close
		def on_preview_close():
			self.preview_window = None
			self.preview_btn.config(text="Show Preview")
		
		self.preview_window.protocol("WM_DELETE_WINDOW", on_preview_close)
		
	def _extract_text(self) -> None:
		"""Extract text from the selected screen area"""
		if not self.chat_area:
			messagebox.showwarning("No Area Selected", "Please select a screen area first.")
			return
			
		if not self.text_extractor.is_tesseract_available():
			messagebox.showerror("OCR Not Available", 
				"Tesseract OCR is not installed or not available.\n"
				"Please install Tesseract OCR to use text extraction.")
			return
		
		# Update status
		self.status_var.set("Extracting text from selected area...")
		self.root.update()
		
		try:
			# Extract text from the selected area
			extracted_text = self.text_extractor.extract_text_from_area(self.chat_area)
			
			# Display the extracted text
			self._display_extracted_text(extracted_text)
			
			screenshot = self.text_extractor.get_last_screenshot()
			if screenshot:
				self.screenshot_label.config(
					text=f"Screenshot captured: {screenshot.width}x{screenshot.height} pixels",
					foreground="green"
				)
			# Update status
			self.status_var.set(f"Text extracted successfully ({len(extracted_text)} characters)")
			
		except Exception as e:
			error_msg = f"Error extracting text: {str(e)}"
			self._display_extracted_text(error_msg)
			self.status_var.set("Error extracting text")
			messagebox.showerror("Extraction Error", error_msg)
	
	def _display_extracted_text(self, text: str) -> None:
		"""Display extracted text in the text display area"""
		self.text_display.config(state=tk.NORMAL)
		self.text_display.delete(1.0, tk.END)
		self.text_display.insert(1.0, text)
		self.text_display.config(state=tk.DISABLED)
		
		# Scroll to top
		self.text_display.see(1.0)
	
	def _clear_extracted_text(self) -> None:
		"""Clear the extracted text display"""
		self.text_display.config(state=tk.NORMAL)
		self.text_display.delete(1.0, tk.END)
		self.text_display.config(state=tk.DISABLED)
		self.status_var.set("Ready")

	def _on_close(self) -> None:
		"""Handle application close"""
		# Clean up area selector
		if self.area_selector:
			self.area_selector._cleanup()
		self.root.destroy()


def main() -> int:
	"""Main entry point for the application"""
	root = tk.Tk()
	try:
		style = ttk.Style()
		if sys.platform == "win32":
			style.theme_use("vista")
	except Exception:
		pass
	app = TextMonitorApp(root)
	root.mainloop()
	return 0


if __name__ == "__main__":
	sys.exit(main())
