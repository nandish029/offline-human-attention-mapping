import customtkinter as ctk
from utils.time_utils import format_duration

class RealtimeUI(ctk.CTkFrame):
    def __init__(self, parent, on_stop, duration_secs):
        super().__init__(parent)
        self.on_stop = on_stop
        self.time_left = duration_secs
        self._build_ui()
        self._tick_timer()

    def _build_ui(self):
        # 1. Header & Mode Display
        self.lbl_mode = ctk.CTkLabel(self, text="Loading Mode...", font=ctk.CTkFont(size=14, weight="bold"), text_color="#AAB7B8")
        self.lbl_mode.pack(pady=(20, 0))
        
        self.lbl_time = ctk.CTkLabel(self, text="00:00", font=ctk.CTkFont(family="Consolas", size=60, weight="bold"))
        self.lbl_time.pack(pady=(5, 10))
        
        # 2. State & Markov Feedback
        self.lbl_state = ctk.CTkLabel(self, text="MAPPING INITIATED...", font=ctk.CTkFont(size=22, weight="bold"), text_color="gray")
        self.lbl_state.pack(pady=5)
        
        self.lbl_feedback = ctk.CTkLabel(self, text="Establishing baseline interaction metrics...", font=ctk.CTkFont(size=14, slant="italic"))
        self.lbl_feedback.pack(pady=(0, 20))
        
        # 3. Professional Telemetry Grid (The Cards)
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="x", padx=30, pady=10)
        self.grid_frame.grid_columnconfigure(0, weight=1)
        self.grid_frame.grid_columnconfigure(1, weight=1)
        
        # Card 1: Input Volume
        card1 = ctk.CTkFrame(self.grid_frame, fg_color="#2B2B2B", corner_radius=10)
        card1.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card1, text="Physical Input Volume", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 0))
        self.lbl_inputs = ctk.CTkLabel(card1, text="-- Keys | -- Clicks", font=ctk.CTkFont(size=16), text_color="#3B8ED0")
        self.lbl_inputs.pack(pady=5)
        ctk.CTkLabel(card1, text="Raw actions in last 30s", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 10))

        # Card 2: Context Switches
        card2 = ctk.CTkFrame(self.grid_frame, fg_color="#2B2B2B", corner_radius=10)
        card2.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card2, text="Context Switch Rate", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 0))
        self.lbl_switches = ctk.CTkLabel(card2, text="-- / min", font=ctk.CTkFont(size=16), text_color="#F39C12")
        self.lbl_switches.pack(pady=5)
        ctk.CTkLabel(card2, text="Frequency of window changes", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 10))

        # Card 3: Action Entropy
        card3 = ctk.CTkFrame(self.grid_frame, fg_color="#2B2B2B", corner_radius=10)
        card3.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card3, text="Action Entropy", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 0))
        self.lbl_entropy = ctk.CTkLabel(card3, text="--", font=ctk.CTkFont(size=16), text_color="#9B59B6")
        self.lbl_entropy.pack(pady=5)
        ctk.CTkLabel(card3, text="Rhythm variance (Lower = Steadier)", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 10))

        # Card 4: Markov Predictor
        card4 = ctk.CTkFrame(self.grid_frame, fg_color="#2B2B2B", corner_radius=10)
        card4.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card4, text="State Stability", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 0))
        self.lbl_persist = ctk.CTkLabel(card4, text="--%", font=ctk.CTkFont(size=16), text_color="#2ECC71")
        self.lbl_persist.pack(pady=5)
        ctk.CTkLabel(card4, text="Probability to remain in current state", font=ctk.CTkFont(size=11), text_color="gray").pack(pady=(0, 10))
        
        ctk.CTkButton(self, text="End Session Early", width=200, height=40, fg_color="#C8504B", hover_color="#A0403C", font=ctk.CTkFont(weight="bold"), command=self.on_stop).pack(pady=30)

    def _tick_timer(self):
        if self.time_left > 0:
            self.lbl_time.configure(text=format_duration(self.time_left))
            self.time_left -= 1
            self.after(1000, self._tick_timer)

    # Added session_mode to dynamically display the rules
    def update_data(self, state, markov, time_left, block_stats=None, session_mode="Interactive Mode"):
        self.time_left = time_left
        
        # Update Mode Label
        if session_mode == "Passive Mode":
            self.lbl_mode.configure(text="[ PASSIVE MODE: Forgiving input pauses ]")
        else:
            self.lbl_mode.configure(text="[ INTERACTIVE MODE: Strict input expected ]")
        
        colors = {"STABLE": "#3B8ED0", "VOLATILE": "#9B59B6", "IDLE": "#7F8C8D"}
        self.lbl_state.configure(text=f"CURRENT STATE: {state}", text_color=colors.get(state, "gray"))
        
        persist_prob = markov.get_probability(state, state) * 100
        self.lbl_persist.configure(text=f"{persist_prob:.1f}%")
        
        if state == "VOLATILE":
            msg = "Observation: High frequency of window switching detected."
        elif state == "IDLE":
            msg = "Observation: Physical interaction paused."
        else:
            msg = "Observation: Sustained interaction pattern."
        self.lbl_feedback.configure(text=msg)
        
        # Populate the Telemetry Cards
        if block_stats:
            self.lbl_inputs.configure(text=f"{block_stats['keys']} Keys | {block_stats['clicks']} Clicks")
            self.lbl_switches.configure(text=f"{block_stats['switch_rate']} / min")
            
            entropy_val = block_stats['entropy']
            # Color code entropy (Low is green/good, high is red/erratic)
            ent_color = "#2ECC71" if entropy_val < 5.0 else "#E74C3C" 
            self.lbl_entropy.configure(text=f"{entropy_val:.2f}", text_color=ent_color)