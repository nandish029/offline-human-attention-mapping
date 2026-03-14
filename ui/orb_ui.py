import tkinter as tk

class FlowOrb(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.config(bg="black")
        self.attributes("-transparentcolor", "black")
        
        size = 24
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # SAFER COORDINATES: 150 pixels inwards so scaling doesn't hide it
        x = int(screen_width - 150)
        y = int(screen_height - 150)
        self.geometry(f"{size}x{size}+{x}+{y}")
        
        self.canvas = tk.Canvas(self, width=size, height=size, bg="black", highlightthickness=0)
        self.canvas.pack()
        
        self.orb = self.canvas.create_oval(2, 2, size-2, size-2, fill="#7F8C8D", outline="#95A5A6", width=2)
        self.lift()

    def update_state(self, state):
        """Changes the orb's color dynamically based on the Markov state."""
        # NEUTRALIZED UI COLORS (No "Good/Bad" Judgment)
        colors = {
            "STABLE": ("#3B8ED0", "#2980B9"),    # Neutral Blue
            "VOLATILE": ("#9B59B6", "#8E44AD"),  # Neutral Purple
            "IDLE": ("#7F8C8D", "#95A5A6")       # Neutral Gray
        }
        
        fill, outline = colors.get(state, ("#7F8C8D", "#95A5A6"))
        self.canvas.itemconfig(self.orb, fill=fill, outline=outline)