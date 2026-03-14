import customtkinter as ctk
from analytics.daily_report import get_daily_stats, get_current_streak

class SessionUI(ctk.CTkFrame):
    def __init__(self, parent, user, on_start, on_view_history):
        super().__init__(parent)
        self.user = user
        self.on_start = on_start
        self.on_view_history = on_view_history
        self._build_ui()

    def _build_ui(self):
        # Top Header Area
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(20, 5))
        
        ctk.CTkLabel(header_frame, text=f"Welcome, {self.user.username}", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left", padx=20)
        
        # The sleek Info Button
        ctk.CTkButton(header_frame, text="ℹ️ Glossary", width=80, fg_color="transparent", border_width=1, text_color="gray", command=self._show_glossary).pack(side="right", padx=20)
        
        # Neutralized Stats
        streak = get_current_streak(self.user.id)
        ctk.CTkLabel(self, text=f"Consecutive Days Mapped: {streak}", font=ctk.CTkFont(size=16, weight="bold"), text_color="gray").pack(pady=(0, 5))

        stats = get_daily_stats(self.user.id)
        ctk.CTkLabel(self, text=f"Today: {stats['count']} sessions | Avg Stability Ratio: {stats['avg_focus']:.1f}%", text_color="#3B8ED0").pack(pady=(0, 15))
        
        # THE MISSING HISTORY BUTTON IS BACK
        ctk.CTkButton(self, text="📊 View Past History", fg_color="#8E44AD", hover_color="#732D91", command=self.on_view_history).pack(pady=(0, 20))

        # Mode Selection
        ctk.CTkLabel(self, text="Select Mode:").pack(pady=5)
        self.mode_var = ctk.StringVar(value="Interactive Mode")
        ctk.CTkRadioButton(self, text="Passive Mode (Reading/Watching)", variable=self.mode_var, value="Passive Mode").pack(pady=5)
        ctk.CTkRadioButton(self, text="Interactive Mode (Coding/Tasks)", variable=self.mode_var, value="Interactive Mode").pack(pady=5)
        
        # Duration Selection
        ctk.CTkLabel(self, text="Duration (minutes):").pack(pady=(20, 5))
        self.duration_var = ctk.StringVar(value="25")
        durations = ["1", "5", "15", "25", "45", "60", "90", "120"]
        ctk.CTkOptionMenu(self, variable=self.duration_var, values=durations).pack(pady=5)
        
        # Neutralized Button Text
        ctk.CTkButton(self, text="Start Data Collection", width=200, height=40, font=ctk.CTkFont(weight="bold"), 
                      command=lambda: self.on_start(self.mode_var.get(), int(self.duration_var.get()))).pack(pady=30)

    # The Popup Window Logic (Also neutralized!)
    def _show_glossary(self):
        popup = ctk.CTkToplevel(self)
        popup.title("System Glossary & Methodology")
        popup.geometry("550x650") # Made slightly larger to fit the detailed math
        popup.resizable(False, False)
        popup.attributes("-topmost", True) 
        
        scroll = ctk.CTkScrollableFrame(popup, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=15, pady=15)
        
        glossary_text = """
🧠 1. CORE ENGINE
• Markov Chain: A stochastic model describing a sequence of possible events. The probability of each event depends only on the state attained in the previous event.

📊 2. ATTENTION STATES (Evaluated every 30s)
• STABLE: Sustained interaction within a primary context.
• VOLATILE: Fragmented attention. High frequency of window switching or highly erratic inputs.
• IDLE: Zero physical interaction detected.

⚙️ 3. INTERACTION METRICS (The Math)
• Stability Ratio (%): 
  ↳ Formula: (Time in STABLE ÷ Total Session Time) × 100
  ↳ What it means: The percentage of your session mapped as highly focused.

• Input Rate (APM - Actions Per Minute): 
  ↳ Formula: (Total Keystrokes + Total Mouse Clicks) ÷ Session Minutes
  ↳ What it means: Your absolute physical interaction volume.

• Context Switch Rate: 
  ↳ Formula: (Total Window Changes) ÷ Session Minutes
  ↳ What it means: The frequency of your attention fragmentation.

• Idle Ratio (%): 
  ↳ Formula: (Time in IDLE ÷ Total Session Time) × 100

• Action Entropy: 
  ↳ Formula: Statistical variance in input timing (Δt between inputs).
  ↳ What it means: Steady, rhythmic typing yields Low Entropy. Rapid, erratic clicking and pausing yields High Entropy.

🔮 4. PREDICTIVE PROBABILITIES
• State Stability: P(A → A)
  ↳ The mathematical likelihood that you will remain in your current state in the next 30-second window.
• State Shift: P(A → B)
  ↳ The likelihood that your context or attention state will fracture or change.

🖥️ 5. CALIBRATION MODES
• Interactive Mode: Engine expects continuous physical input (Ideal for Coding, Writing, Design).
• Passive Mode: Engine forgives long input pauses, treating them as reading/watching rather than IDLE.
        """
        
        ctk.CTkLabel(scroll, text=glossary_text, font=ctk.CTkFont(family="Consolas", size=13), justify="left", wraplength=480).pack(anchor="w", pady=5)
        
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)
        ctk.CTkButton(btn_frame, text="Close Glossary", width=150, command=popup.destroy).pack()