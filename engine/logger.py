import time
import threading
from pynput import mouse, keyboard
import pygetwindow as gw

class InteractionLogger:
    def __init__(self):
        self.events = []
        self.app_usage = {}
        self.mouse_listener = None
        self.keyboard_listener = None
        self.is_tracking = False
        self.current_window = "Unknown"
        self.window_thread = None
        
        self.session_action_count = 0
        self.session_mouse_count = 0     # NEW
        self.session_key_count = 0       # NEW
        self.session_switch_count = 0    # NEW

    def _track_active_window(self):
        while self.is_tracking:
            try:
                win = gw.getActiveWindow()
                if win and win.title:
                    title = win.title.split('-')[-1].strip()
                    if not title:
                        title = "Unknown App"
                        
                    # NEW: Check if the window actually changed
                    if title != self.current_window and self.current_window != "Unknown":
                        self.session_switch_count += 1
                        
                    self.current_window = title
                    self.app_usage[title] = self.app_usage.get(title, 0) + 1
            except Exception:
                pass
            time.sleep(1)

    def log_event(self, event_type):
        if self.is_tracking:
            self.session_action_count += 1
            if event_type == "click":
                self.session_mouse_count += 1
            elif event_type == "key":
                self.session_key_count += 1
                
            self.events.append({
                "type": event_type, 
                "time": time.time(),
                "app": self.current_window
            })

    # ... (Keep _on_click, _on_press, start_tracking, stop_tracking exactly the same) ...
    def _on_click(self, x, y, button, pressed):
        if pressed:
            self.log_event("click")

    def _on_press(self, key):
        self.log_event("key")

    def start_tracking(self):
        self.events = []
        self.app_usage = {}
        self.session_action_count = 0
        self.is_tracking = True
        
        self.mouse_listener = mouse.Listener(on_click=self._on_click)
        self.keyboard_listener = keyboard.Listener(on_press=self._on_press)
        self.mouse_listener.start()
        self.keyboard_listener.start()
        
        self.window_thread = threading.Thread(target=self._track_active_window, daemon=True)
        self.window_thread.start()

    def stop_tracking(self):
        self.is_tracking = False
        if self.mouse_listener:
            self.mouse_listener.stop()
        if self.keyboard_listener:
            self.keyboard_listener.stop()

    
    def get_and_clear_events(self):
        events = self.events[:]
        self.events.clear()
        return events
        
    def get_app_usage(self):
        return self.app_usage

    def get_action_count(self):
        return self.session_action_count
        
    # NEW GETTERS
    def get_advanced_counts(self):
        return {
            "mouse": self.session_mouse_count,
            "keyboard": self.session_key_count,
            "switches": self.session_switch_count
        }