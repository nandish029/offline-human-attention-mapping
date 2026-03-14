import time
import json
import threading
from engine.logger import InteractionLogger
from focus.session_model import FocusSession
# Notice we added execute_read so the ML model can study your history!
from database.queries import execute_write, execute_read

class MarkovPredictor:
    def __init__(self, user_id):
        # We start with '1' in every slot to prevent division by zero (Laplace Smoothing)
        self.transitions = {
            "STABLE": {"STABLE": 1, "VOLATILE": 1, "IDLE": 1},
            "VOLATILE": {"STABLE": 1, "VOLATILE": 1, "IDLE": 1},
            "IDLE": {"STABLE": 1, "VOLATILE": 1, "IDLE": 1}
        }
        self._learn_from_history(user_id)

    def _learn_from_history(self, user_id):
        """The ML Training Phase: Reads all past sessions from the database."""
        rows = execute_read("SELECT state_history_json FROM sessions WHERE user_id=?", (user_id,))
        for row in rows:
            if row["state_history_json"]:
                history = json.loads(row["state_history_json"])
                # Map every single state change the user has ever made
                for i in range(len(history) - 1):
                    current_s = history[i]
                    next_s = history[i+1]
                    if current_s in self.transitions and next_s in self.transitions[current_s]:
                        self.transitions[current_s][next_s] += 1
                        
    def get_probability(self, current_state, target_state):
        """Calculates the exact prediction based on historical data."""
        if current_state not in self.transitions: return 0.0
        total = sum(self.transitions[current_state].values())
        return self.transitions[current_state].get(target_state, 0) / total


class FocusController:
    def __init__(self, on_update, on_complete):
        self.on_update = on_update
        self.on_complete = on_complete
        self.logger = InteractionLogger()
        self.session = None
        self.is_running = False
        self._thread = None
        self.markov = None 

    def start_session(self, user_id, mode, duration):
        self.session = FocusSession(user_id=user_id, mode=mode, duration_target=duration)
        self.session.start_time = int(time.time())
        self.is_running = True
        self.logger.start_tracking()
        
        # Initialize the REAL machine learning algorithm!
        self.markov = MarkovPredictor(user_id)
        
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def _run_loop(self):
        target_end = self.session.start_time + (self.session.duration_target * 60)
        
        while self.is_running:
            time.sleep(1)
            now = int(time.time())
            
            if now % 30 == 0:
                events = self.logger.get_and_clear_events()
                
                block_keys = sum(1 for e in events if e["type"] == "key")
                block_clicks = sum(1 for e in events if e["type"] == "click")
                block_switches = 0
                block_entropy = 0.0
                
                if not events:
                    # MODE LOGIC: Passive vs Interactive
                    if self.session.mode == "Passive Mode":
                        state = "STABLE" # Forgives pauses (Reading/Watching)
                    else:
                        state = "IDLE"   # Demands continuous input (Coding/Tasking)
                else:
                    # 1. Calculate Context Switches for THIS block
                    current_app = events[0]["app"]
                    for e in events:
                        if e["app"] != current_app:
                            block_switches += 1
                            current_app = e["app"]
                            
                    # 2. Calculate Action Entropy (Variance of input timing)
                    if len(events) > 1:
                        times = sorted([e["time"] for e in events])
                        deltas = [times[i] - times[i-1] for i in range(1, len(times))]
                        mean_delta = sum(deltas) / len(deltas)
                        variance = sum((d - mean_delta) ** 2 for d in deltas) / len(deltas)
                        block_entropy = min(99.9, variance)
                            
                    # 3. Determine State 
                    if block_switches > 2:
                        state = "VOLATILE"
                    else:
                        state = "STABLE"
                    
                self.session.state_history.append(state)
                time_left = max(0, target_end - now)
                
                # 4. Calculate Running Idle Ratio
                total_blocks = len(self.session.state_history)
                idle_blocks = self.session.state_history.count("IDLE")
                running_idle_ratio = (idle_blocks / total_blocks) * 100
                
                # 5. Package ALL stats to send to the UI
                block_stats = {
                    "keys": block_keys,
                    "clicks": block_clicks,
                    "switch_rate": block_switches * 2, # Convert to Per-Minute
                    "entropy": block_entropy,
                    "idle_ratio": running_idle_ratio
                }
                
                # 6. Feed the current state to the Markov model to get the prediction
                self.on_update(state, self.markov, time_left, block_stats)
                
            if now >= target_end:
                self.stop_session()
                break

    def stop_session(self):
        if not self.is_running or not self.session:
            return
            
        self.is_running = False
        self.logger.stop_tracking()
        end_time = int(time.time())
        
        total = max(1, len(self.session.state_history))
        focus_pct = (self.session.state_history.count("STABLE") / total) * 100
        vol_pct = (self.session.state_history.count("VOLATILE") / total) * 100
        idle_pct = (self.session.state_history.count("IDLE") / total) * 100

        state_json = json.dumps(self.session.state_history)
        app_json = json.dumps(self.logger.get_app_usage())
        counts = self.logger.get_advanced_counts()
        
        self.session.mouse_actions = counts["mouse"]
        self.session.keyboard_actions = counts["keyboard"]
        self.session.window_switches = counts["switches"]
        self.session.app_usage = self.logger.get_app_usage()

        execute_write("""
        INSERT INTO sessions 
        (user_id, mode, start_time, end_time, focus_pct, volatile_pct, idle_pct, 
         mouse_actions, keyboard_actions, window_switches, state_history_json, app_usage_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            self.session.user_id, self.session.mode, self.session.start_time, end_time, 
            focus_pct, vol_pct, idle_pct,
            counts["mouse"], counts["keyboard"], counts["switches"],
            state_json, app_json
        ))
        
        self.on_complete(self.session)