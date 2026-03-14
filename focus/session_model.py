from dataclasses import dataclass, field
from typing import List

@dataclass
class FocusSession:
    user_id: int
    mode: str
    duration_target: int
    start_time: int = 0
    state_history: List[str] = field(default_factory=list)
    app_usage: dict = field(default_factory=dict)
    total_actions: int = 0
    # NEW: Advanced metrics
    mouse_actions: int = 0
    keyboard_actions: int = 0
    window_switches: int = 0