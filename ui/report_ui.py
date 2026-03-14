import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as mpatches

class ReportUI(ctk.CTkFrame):
    def __init__(self, parent, report_data, session, on_done):
        super().__init__(parent)
        self.data = report_data
        self.session = session
        self.on_done = on_done
        self._build_ui()

    def _build_ui(self):
        # Top Title
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", pady=(10, 5))
        ctk.CTkLabel(title_frame, text="Session Mapping Complete", font=ctk.CTkFont(size=22, weight="bold")).pack()
        
        # Heatmap Row (Full Width)
        heat_frame = ctk.CTkFrame(self, fg_color="transparent")
        heat_frame.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(heat_frame, text="Attention State Timeline", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w")
        self._draw_heatmap(heat_frame)
        
        # Grid Row for Pie Chart and Metrics
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True, padx=20, pady=5)
        grid_frame.grid_columnconfigure(0, weight=1)
        grid_frame.grid_columnconfigure(1, weight=1)
        
        # Left Column: Context Distribution (Pie)
        left_col = ctk.CTkFrame(grid_frame, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(left_col, text="Context Distribution", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w")
        self._draw_pie_chart(left_col)
        
        # Right Column: Interaction Metrics Grid
        right_col = ctk.CTkFrame(grid_frame, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        ctk.CTkLabel(right_col, text="Interaction Metrics", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w")
        self._draw_metrics_grid(right_col)
        
        # Bottom Finish Button
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=(5, 15))
        ctk.CTkButton(btn_frame, text="Finish & Close", width=180, height=40, font=ctk.CTkFont(weight="bold"), command=self.on_done).pack()

    def _draw_heatmap(self, parent):
        if not self.session.state_history:
            ctk.CTkLabel(parent, text="Insufficient data.", text_color="gray").pack(pady=10)
            return

        # Short and wide heatmap
        fig = Figure(figsize=(8, 1.2), dpi=100, facecolor='#2B2B2B')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2B2B2B')
        
        color_map = {"STABLE": "#3B8ED0", "VOLATILE": "#9B59B6", "IDLE": "#7F8C8D"}
        
        for i, state in enumerate(self.session.state_history):
            color = color_map.get(state, "#7F8C8D")
            ax.broken_barh([(i * 0.5, 0.5)], (0, 1), facecolors=color)
            
        ax.set_ylim(0, 1)
        ax.set_xlim(0, max(1, len(self.session.state_history) * 0.5))
        ax.set_xlabel("Minutes", color='gray', fontsize=8)
        ax.set_yticks([]) 
        ax.tick_params(colors='gray', labelsize=8)
        
        for spine in ax.spines.values():
            spine.set_edgecolor('gray')
            
        # Legend placed above the graph tightly
        legend_elements = [
            mpatches.Patch(color='#3B8ED0', label='Stable'),
            mpatches.Patch(color='#9B59B6', label='Volatile'),
            mpatches.Patch(color='#7F8C8D', label='Idle')
        ]
        ax.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, 1.5), 
                  ncol=3, facecolor='#2B2B2B', edgecolor='none', labelcolor='white', fontsize=8)

        fig.subplots_adjust(top=0.7, bottom=0.3, left=0.02, right=0.98)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack()

    def _draw_pie_chart(self, parent):
        if self.session.app_usage:
            sorted_apps = sorted(self.session.app_usage.items(), key=lambda x: x[1], reverse=True)
            top_apps = sorted_apps[:4]
            other_secs = sum(secs for _, secs in sorted_apps[4:])
            
            apps = [app for app, secs in top_apps]
            times = [secs for _, secs in top_apps]
            if other_secs > 0:
                apps.append("Other")
                times.append(other_secs)
            
            # Squarish aspect for the left column
            fig = Figure(figsize=(4, 3.2), dpi=100, facecolor='#2B2B2B')
            ax = fig.add_subplot(111)
            
            wedges, texts, autotexts = ax.pie(
                times, 
                labels=None, 
                autopct='%1.1f%%', 
                startangle=140,
                textprops={'fontsize': 8, 'color': 'white'},
                pctdistance=0.7
            )
            
            # Legend moved BELOW the pie chart so it never hides
            ax.legend(wedges, apps, loc="upper center", bbox_to_anchor=(0.5, -0.05), 
                      ncol=2, facecolor='#2B2B2B', edgecolor='gray', labelcolor='white', fontsize=8)
            
            fig.subplots_adjust(top=0.95, bottom=0.3, left=0.05, right=0.95)
            canvas = FigureCanvasTkAgg(fig, master=parent)
            canvas.draw()
            canvas.get_tk_widget().pack()

    def _draw_metrics_grid(self, parent):
        import time
        actual_minutes = max(1, (time.time() - self.session.start_time) / 60)
        
        mouse_rate = self.session.mouse_actions / actual_minutes
        key_rate = self.session.keyboard_actions / actual_minutes
        switch_rate = self.session.window_switches / actual_minutes
        
        idle_count = self.session.state_history.count("IDLE")
        total_states = max(1, len(self.session.state_history))
        idle_ratio = (idle_count / total_states) * 100
        
        f = ctk.CTkFrame(parent, fg_color="#333333", corner_radius=8)
        f.pack(pady=5, fill="both", expand=True)
        
        metrics = [
            ("Stability Ratio:", f"{self.data['quality']:.1f}%"),
            ("Switch Rate:", f"{switch_rate:.1f} /min"),
            ("Idle Ratio:", f"{idle_ratio:.1f}%"),
            ("Keyboard Input:", f"{int(key_rate)} APM"),
            ("Mouse Input:", f"{int(mouse_rate)} APM"),
        ]
        
        # Professional tabular spacing
        for label, value in metrics:
            row = ctk.CTkFrame(f, fg_color="transparent")
            row.pack(fill="x", pady=8, padx=15)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=12), text_color="#AAB7B8").pack(side="left")
            ctk.CTkLabel(row, text=value, font=ctk.CTkFont(size=12, weight="bold"), text_color="white").pack(side="right")