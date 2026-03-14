import json
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.patches as mpatches
from database.queries import execute_read
from datetime import datetime

class HistoryUI(ctk.CTkFrame):
    def __init__(self, parent, user_id, on_back):
        super().__init__(parent)
        self.user_id = user_id
        self.on_back = on_back
        self.history_data = self._fetch_history()
        self._build_ui()

    def _fetch_history(self):
        # Fetches all columns, including our new JSON data
        rows = execute_read("SELECT * FROM sessions WHERE user_id=? ORDER BY start_time DESC", (self.user_id,))
        data = {}
        for r in rows:
            dt_str = datetime.fromtimestamp(r["start_time"]).strftime('%Y-%m-%d')
            if dt_str not in data:
                data[dt_str] = []
            data[dt_str].append(dict(r)) # Convert SQLite Row to standard Dictionary
        return data

    def _build_ui(self):
        ctk.CTkLabel(self, text="Analytics Dashboard", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(20, 10))
        
        if not self.history_data:
            ctk.CTkLabel(self, text="No session history found yet. Complete a session first!", text_color="gray").pack(pady=50)
            ctk.CTkButton(self, text="Back to Dashboard", command=self.on_back).pack(pady=20)
            return

        dates = list(self.history_data.keys())
        self.selected_date = ctk.StringVar(value=dates[0])
        
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20)
        
        ctk.CTkLabel(header_frame, text="Select Date:").pack(side="left", padx=10)
        ctk.CTkOptionMenu(header_frame, variable=self.selected_date, values=dates, command=self._draw_view).pack(side="left")
        ctk.CTkButton(header_frame, text="Back to Dashboard", width=120, command=self.on_back).pack(side="right", padx=10)

        # Container for the chart and the session list
        self.content_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self._draw_view(dates[0])

    def _draw_view(self, date_str):
        # Clear previous content
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        sessions = self.history_data[date_str][:]
        sessions.reverse() # Chronological order for the chart
        
        focus_scores = [s["focus_pct"] for s in sessions]
        avg_focus = sum(focus_scores) / len(focus_scores) if focus_scores else 0
        
        # 1. Daily Summary
        summary_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        summary_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(summary_frame, text=f"📊 Total Sessions: {len(sessions)} | 🎯 Avg Stability: {avg_focus:.1f}%", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=10)

        # 2. Daily Line Chart
        fig = Figure(figsize=(6, 2.5), dpi=100, facecolor='#2B2B2B')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2B2B2B')
        
        x_labels = [f"S{i+1}" for i in range(len(sessions))]
        ax.plot(x_labels, focus_scores, color='gray', linestyle='--', alpha=0.5)
        
        for i, s in enumerate(sessions):
            dot_color = '#3B8ED0' if s["mode"] == "Interactive Mode" else '#8E44AD'
            ax.plot(x_labels[i], s["focus_pct"], marker='o', color=dot_color, markersize=8)
        
        ax.set_ylim(-5, 105)
        ax.tick_params(colors='white', labelsize=8)
        for spine in ax.spines.values():
            spine.set_edgecolor('gray')
            
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.content_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", pady=10)

        # 3. Individual Session Drill-Down List
        ctk.CTkLabel(self.content_frame, text="Individual Sessions (Click for details)", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(20, 5), padx=10)
        
        for i, s in enumerate(reversed(sessions)): # Show newest first in the list
            start_str = datetime.fromtimestamp(s["start_time"]).strftime('%H:%M')
            btn_text = f"Session {len(sessions)-i}  |  Time: {start_str}  |  Stability: {s['focus_pct']:.1f}%"
            
            # Pass the specific session dictionary to the popup generator safely
            cmd = lambda session_data=s: self._show_session_popup(session_data)
            ctk.CTkButton(self.content_frame, text=btn_text, fg_color="#333333", hover_color="#444444", anchor="w", command=cmd).pack(fill="x", padx=10, pady=2)

    def _show_session_popup(self, s):
        """Generates a professional popup showing the historical graphs for a specific session."""
        popup = ctk.CTkToplevel(self)
        popup.title(f"Historical Session Mapping")
        popup.geometry("600x650")
        popup.attributes("-topmost", True)
        
        scroll = ctk.CTkScrollableFrame(popup, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=15, pady=15)
        
        start_str = datetime.fromtimestamp(s["start_time"]).strftime('%I:%M %p')
        ctk.CTkLabel(scroll, text=f"Session Record: {start_str}", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(0, 15))
        
        # 1. Timeline Heatmap
        ctk.CTkLabel(scroll, text="Attention State Timeline", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w")
        state_history = json.loads(s.get("state_history_json") or "[]")
        
        if state_history:
            fig_heat = Figure(figsize=(6, 1.2), dpi=100, facecolor='#2B2B2B')
            ax_heat = fig_heat.add_subplot(111)
            ax_heat.set_facecolor('#2B2B2B')
            
            color_map = {"STABLE": "#3B8ED0", "VOLATILE": "#9B59B6", "IDLE": "#7F8C8D"}
            for i, state in enumerate(state_history):
                ax_heat.broken_barh([(i * 0.5, 0.5)], (0, 1), facecolors=color_map.get(state, "#7F8C8D"))
                
            ax_heat.set_ylim(0, 1)
            ax_heat.set_xlim(0, max(1, len(state_history) * 0.5))
            ax_heat.set_yticks([]) 
            ax_heat.tick_params(colors='gray', labelsize=8)
            for spine in ax_heat.spines.values(): spine.set_edgecolor('gray')
            
            fig_heat.tight_layout()
            FigureCanvasTkAgg(fig_heat, master=scroll).get_tk_widget().pack(pady=5)
        else:
            ctk.CTkLabel(scroll, text="No timeline data available.", text_color="gray").pack()

        # 2. Context Pie Chart
        ctk.CTkLabel(scroll, text="Context Distribution", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", pady=(20, 5))
        app_usage = json.loads(s.get("app_usage_json") or "{}")
        
        if app_usage:
            sorted_apps = sorted(app_usage.items(), key=lambda x: x[1], reverse=True)
            top_apps = sorted_apps[:4]
            apps = [app for app, secs in top_apps]
            times = [secs for _, secs in top_apps]
            
            fig_pie = Figure(figsize=(5, 3), dpi=100, facecolor='#2B2B2B')
            ax_pie = fig_pie.add_subplot(111)
            wedges, _, _ = ax_pie.pie(times, autopct='%1.1f%%', textprops={'fontsize': 8, 'color': 'white'})
            ax_pie.legend(wedges, apps, loc="center left", bbox_to_anchor=(1, 0.5), facecolor='#2B2B2B', labelcolor='white', fontsize=8)
            
            fig_pie.subplots_adjust(left=0.0, bottom=0.1, right=0.6)
            FigureCanvasTkAgg(fig_pie, master=scroll).get_tk_widget().pack()
        else:
            ctk.CTkLabel(scroll, text="No context data available.", text_color="gray").pack()

        # 3. Metrics
        duration_mins = max(1, (s["end_time"] - s["start_time"]) / 60)
        
        # The 'or 0' forces any blank (None) database values to become a safe 0
        kb_actions = s.get("keyboard_actions") or 0
        m_actions = s.get("mouse_actions") or 0
        switches = s.get("window_switches") or 0
        
        key_rate = kb_actions / duration_mins
        mouse_rate = m_actions / duration_mins
        
        f = ctk.CTkFrame(scroll, fg_color="#333333", corner_radius=8)
        f.pack(pady=15, fill="x")
        
        metrics = [
            ("Stability Ratio:", f"{s['focus_pct']:.1f}%"),
            ("Keyboard Input:", f"{int(key_rate)} APM"),
            ("Mouse Input:", f"{int(mouse_rate)} APM"),
            ("Context Switches:", f"{switches}")
        ]
        
        for label, value in metrics:
            row = ctk.CTkFrame(f, fg_color="transparent")
            row.pack(fill="x", pady=5, padx=15)
            ctk.CTkLabel(row, text=label, text_color="#AAB7B8").pack(side="left")
            ctk.CTkLabel(row, text=value, font=ctk.CTkFont(weight="bold")).pack(side="right")
            
        ctk.CTkButton(scroll, text="Close Report", command=popup.destroy).pack(pady=20)