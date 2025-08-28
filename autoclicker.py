import threading
import time
import sys
import tkinter as tk
from tkinter import ttk, messagebox

import mouse as mouse_lib
import keyboard as keyboard_lib


class ClickerEngine:
	def __init__(self) -> None:
		self._stop_event = threading.Event()
		self._thread = None  # threading.Thread | None
		self._target_position = None  # tuple[int, int] | None
		self._interval_seconds = 0.1

	def start(self, target_position: tuple[int, int], clicks_per_second: float) -> None:
		self.stop()
		self._target_position = target_position
		self._interval_seconds = 1.0 / max(clicks_per_second, 0.0001)
		self._stop_event.clear()

		def run() -> None:
			try:
				while not self._stop_event.is_set():
					mouse_lib.move(self._target_position[0], self._target_position[1], absolute=True, duration=0)
					mouse_lib.click(button="left")
					if self._stop_event.wait(self._interval_seconds):
						break
			except Exception:
				# Surface errors to caller via UI; engine itself is silent
				pass

		self._thread = threading.Thread(target=run, daemon=True)
		self._thread.start()

	def stop(self) -> None:
		self._stop_event.set()
		if self._thread and self._thread.is_alive():
			try:
				self._thread.join(timeout=0.5)
			except Exception:
				pass
		self._thread = None

	def is_running(self) -> bool:
		return bool(self._thread and self._thread.is_alive())


class AutoClickerApp:
	def __init__(self, root: tk.Tk) -> None:
		self.root = root
		self.root.title("Auto Clicker")
		self.root.resizable(False, False)

		self.engine = ClickerEngine()
		self.waiting_for_target = False
		self.mouse_hook = None
		self.target_position = None  # tuple[int, int] | None

		self._build_ui()
		self._bind_global_hotkeys()
		self.root.protocol("WM_DELETE_WINDOW", self._on_close)

	def _build_ui(self) -> None:
		main = ttk.Frame(self.root, padding=12)
		main.grid(row=0, column=0, sticky="nsew")

		cps_label = ttk.Label(main, text="Clicks per second (CPS):")
		cps_label.grid(row=0, column=0, sticky="w")
		self.cps_var = tk.StringVar(value="10")
		self.cps_entry = ttk.Entry(main, textvariable=self.cps_var, width=10)
		self.cps_entry.grid(row=0, column=1, padx=(8, 0), sticky="w")

		self.start_btn = ttk.Button(main, text="Start", command=self.handle_start)
		self.start_btn.grid(row=1, column=0, pady=(10, 0), sticky="ew")
		self.stop_btn = ttk.Button(main, text="Stop (Esc)", command=self.handle_stop, state=tk.DISABLED)
		self.stop_btn.grid(row=1, column=1, pady=(10, 0), sticky="ew")

		self.status_var = tk.StringVar(value="Idle")
		status_label = ttk.Label(main, textvariable=self.status_var)
		status_label.grid(row=2, column=0, columnspan=2, pady=(10, 0), sticky="w")

		for i in range(2):
			main.columnconfigure(i, weight=1)

	def _bind_global_hotkeys(self) -> None:
		keyboard_lib.add_hotkey("esc", lambda: self.handle_stop())

	def _get_cps(self) -> float:
		try:
			cps = float(self.cps_var.get())
			if cps <= 0:
				raise ValueError
			return cps
		except ValueError:
			messagebox.showerror("Invalid CPS", "Please enter a positive number for CPS.")
			raise

	def handle_start(self) -> None:
		try:
			_ = self._get_cps()
		except Exception:
			return

		self.engine.stop()
		self.target_position = None
		self.waiting_for_target = True

		self.start_btn.config(state=tk.DISABLED)
		self.stop_btn.config(state=tk.NORMAL)
		self.status_var.set("Waiting for your next mouse click to set target...")

		def on_mouse_down() -> None:
			if not self.waiting_for_target:
				return
			x, y = mouse_lib.get_position()
			self.target_position = (x, y)
			self.waiting_for_target = False

			def finish() -> None:
				self._remove_mouse_hook()
				self._begin_clicking()
			self.root.after(0, finish)

		self._install_mouse_hook(on_mouse_down)

	def _install_mouse_hook(self, callback) -> None:
		self._remove_mouse_hook()
		self.mouse_hook = mouse_lib.on_button(callback=callback, buttons=("left", "right", "middle"), types=("down",))

	def _remove_mouse_hook(self) -> None:
		if self.mouse_hook is not None:
			try:
				mouse_lib.unhook(self.mouse_hook)
			except Exception:
				pass
		self.mouse_hook = None

	def _begin_clicking(self) -> None:
		if self.target_position is None:
			return
		try:
			cps = self._get_cps()
		except Exception:
			return

		self.engine.start(self.target_position, cps)
		self.status_var.set(f"Clicking at {self.target_position} | {cps:.2f} CPS (Esc to stop)")

	def handle_stop(self) -> None:
		self.waiting_for_target = False
		self._remove_mouse_hook()
		self.engine.stop()
		self.start_btn.config(state=tk.NORMAL)
		self.stop_btn.config(state=tk.DISABLED)
		self.status_var.set("Stopped. Idle")

	def _on_close(self) -> None:
		self.handle_stop()
		self.root.destroy()


def main() -> int:
	root = tk.Tk()
	try:
		style = ttk.Style()
		if sys.platform == "win32":
			style.theme_use("vista")
	except Exception:
		pass
	app = AutoClickerApp(root)
	root.mainloop()
	return 0


if __name__ == "__main__":
	sys.exit(main())
