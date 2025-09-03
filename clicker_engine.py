"""
Clicker Engine Module

This module provides functionality for automated mouse clicking.
It can be used independently or integrated into other applications.
"""

import threading
import time
import random
import mouse as mouse_lib


class ClickerEngine:
	"""Handles automated mouse clicking functionality"""
	
	def __init__(self) -> None:
		"""Initialize the ClickerEngine"""
		self._stop_event = threading.Event()
		self._thread = None  # threading.Thread | None
		self._target_position = None  # tuple[int, int] | None
		self._interval_seconds = 0.1
		self._use_random_interval = False
		self._min_interval = 0.1
		self._max_interval = 0.5

	def start(self, target_position: tuple[int, int], clicks_per_second: float, use_random_interval: bool = False, min_interval: float = 0.1, max_interval: float = 0.5) -> None:
		"""
		Start automated clicking at the specified position.
		
		Args:
			target_position: (x, y) coordinates to click
			clicks_per_second: Number of clicks per second
			use_random_interval: Whether to use random intervals between clicks
			min_interval: Minimum interval in seconds (for random mode)
			max_interval: Maximum interval in seconds (for random mode)
		"""
		self.stop()
		self._target_position = target_position
		self._use_random_interval = use_random_interval
		self._min_interval = min_interval
		self._max_interval = max_interval
		
		if not use_random_interval:
			self._interval_seconds = 1.0 / max(clicks_per_second, 0.0001)
		
		self._stop_event.clear()

		def run() -> None:
			try:
				while not self._stop_event.is_set():
					mouse_lib.move(self._target_position[0], self._target_position[1], absolute=True, duration=0)
					mouse_lib.click(button="left")
					
					if self._use_random_interval:
						# Generate random interval between min and max
						random_interval = random.uniform(self._min_interval, self._max_interval)
						if self._stop_event.wait(random_interval):
							break
					else:
						if self._stop_event.wait(self._interval_seconds):
							break
			except Exception:
				# Surface errors to caller via UI; engine itself is silent
				pass

		self._thread = threading.Thread(target=run, daemon=True)
		self._thread.start()

	def stop(self) -> None:
		"""Stop the automated clicking"""
		self._stop_event.set()
		if self._thread and self._thread.is_alive():
			try:
				self._thread.join(timeout=0.5)
			except Exception:
				pass
		self._thread = None

	def is_running(self) -> bool:
		"""
		Check if the clicker is currently running.
		
		Returns:
			True if running, False otherwise
		"""
		return bool(self._thread and self._thread.is_alive())
