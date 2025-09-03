"""
Area Selector Module

This module provides functionality for selecting rectangular areas on the screen
with visual feedback. It's designed to be used with GUI applications that need
to allow users to select specific screen regions.
"""

import tkinter as tk
from tkinter import messagebox
from typing import Callable, Tuple, Optional


class AreaSelector:
	"""Handles screen area selection with visual feedback"""
	
	def __init__(self, callback: Callable[[Tuple[int, int, int, int]], None]):
		"""
		Initialize the AreaSelector.
		
		Args:
			callback: Function to call when area selection is completed.
				Should accept a tuple of (left, top, right, bottom) coordinates.
		"""
		self.callback = callback
		self.selection_window: Optional[tk.Toplevel] = None
		self.start_pos: Optional[Tuple[int, int]] = None
		self.end_pos: Optional[Tuple[int, int]] = None
		self.is_selecting = False
		
	def start_selection(self) -> None:
		"""Start the area selection process"""
		if self.is_selecting:
			return
			
		self.is_selecting = True
		self._create_selection_window()
		
	def _create_selection_window(self) -> None:
		"""Create a fullscreen transparent window for area selection"""
		self.selection_window = tk.Toplevel()
		self.selection_window.attributes('-fullscreen', True)
		self.selection_window.attributes('-alpha', 0.3)
		self.selection_window.attributes('-topmost', True)
		self.selection_window.configure(bg='black')
		self.selection_window.overrideredirect(True)
		
		# Create canvas for drawing selection rectangle
		self.canvas = tk.Canvas(
			self.selection_window, 
			highlightthickness=0,
			bg='black'
		)
		self.canvas.pack(fill=tk.BOTH, expand=True)
		
		# Bind mouse events
		self.canvas.bind('<Button-1>', self._on_mouse_down)
		self.canvas.bind('<B1-Motion>', self._on_mouse_drag)
		self.canvas.bind('<ButtonRelease-1>', self._on_mouse_up)
		self.canvas.bind('<Escape>', self._cancel_selection)
		
		# Add instructions
		self.canvas.create_text(
			self.selection_window.winfo_screenwidth() // 2,
			50,
			text="Click and drag to select chat area. Press ESC to cancel.",
			fill='white',
			font=('Arial', 16)
		)
		
		# Focus the window to capture keyboard events
		self.selection_window.focus_set()
		
	def _on_mouse_down(self, event) -> None:
		"""Handle mouse button press"""
		self.start_pos = (event.x, event.y)
		self._safe_canvas_delete('selection')
		
	def _on_mouse_drag(self, event) -> None:
		"""Handle mouse drag to show selection rectangle"""
		if self.start_pos:
			self.end_pos = (event.x, event.y)
			self._safe_canvas_delete('selection')
			
			# Draw selection rectangle
			x1, y1 = self.start_pos
			x2, y2 = self.end_pos
			self._safe_canvas_create_rectangle(x1, y1, x2, y2)
			
	def _on_mouse_up(self, event) -> None:
		"""Handle mouse button release to complete selection"""
		if self.start_pos:
			self.end_pos = (event.x, event.y)
			self._complete_selection()
			
	def _complete_selection(self) -> None:
		"""Complete the area selection"""
		if self.start_pos and self.end_pos:
			# Calculate area coordinates
			x1, y1 = self.start_pos
			x2, y2 = self.end_pos
			
			# Ensure proper rectangle (top-left to bottom-right)
			left = min(x1, x2)
			top = min(y1, y2)
			right = max(x1, x2)
			bottom = max(y1, y2)
			
			# Only accept selections with minimum size
			if right - left > 10 and bottom - top > 10:
				area = (left, top, right, bottom)
				self.callback(area)
				self._cleanup()  # Only cleanup on successful selection
			else:
				# Show warning but don't cleanup - let user try again
				messagebox.showwarning("Selection Too Small", "Please select a larger area (minimum 10x10 pixels)")
				# Reset for another attempt
				self.start_pos = None
				self.end_pos = None
				# Safely clear the selection rectangle
				self._safe_canvas_delete('selection')
		
	def _cancel_selection(self, event=None) -> None:
		"""Cancel the area selection"""
		self._cleanup()
		
	def _safe_canvas_delete(self, tag: str) -> None:
		"""Safely delete canvas items, handling cases where canvas is destroyed"""
		try:
			if self.canvas and self.selection_window and self.selection_window.winfo_exists():
				self.canvas.delete(tag)
		except (tk.TclError, AttributeError):
			# Canvas or window has been destroyed, ignore the error
			pass
			
	def _safe_canvas_create_rectangle(self, x1: int, y1: int, x2: int, y2: int) -> None:
		"""Safely create rectangle on canvas, handling cases where canvas is destroyed"""
		try:
			if self.canvas and self.selection_window and self.selection_window.winfo_exists():
				self.canvas.create_rectangle(
					x1, y1, x2, y2,
					outline='red',
					width=2,
					tags='selection'
				)
		except (tk.TclError, AttributeError):
			# Canvas or window has been destroyed, ignore the error
			pass

	def _cleanup(self) -> None:
		"""Clean up the selection window"""
		self.is_selecting = False
		if self.selection_window:
			self.selection_window.destroy()
			self.selection_window = None
		self.start_pos = None
		self.end_pos = None
