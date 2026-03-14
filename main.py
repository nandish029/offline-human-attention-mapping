import customtkinter as ctk
from database.db import init_db
from ui.login_ui import LoginUI
from ui.session_ui import SessionUI
from ui.realtime_ui import RealtimeUI
from ui.report_ui import ReportUI
from ui.history_ui import HistoryUI
from ui.orb_ui import FlowOrb
from focus.focus_controller import FocusController

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Attention Mapper")
        self.geometry("900x700")
        self.current_user = None
        self.controller = None
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        
        self.show_login()

    def _clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_login(self):
        self._clear_container()
        LoginUI(self.container, self.on_login_success).pack(fill="both", expand=True)

    def on_login_success(self, user):
        self.current_user = user
        self.show_session_setup()

    def show_session_setup(self):
        self._clear_container()
        if hasattr(self, 'flow_orb') and self.flow_orb.winfo_exists():
            self.flow_orb.destroy()
        SessionUI(self.container, self.current_user, self.start_session, self.show_history).pack(fill="both", expand=True)

    def show_history(self):
        self._clear_container()
        HistoryUI(self.container, self.current_user.id, self.show_session_setup).pack(fill="both", expand=True)

    def start_session(self, mode, duration):
        self._clear_container()
        self.realtime_ui = RealtimeUI(self.container, self.stop_session, duration * 60)
        self.realtime_ui.pack(fill="both", expand=True)
        
        self.controller = FocusController(self.update_realtime, self.session_complete)
        self.controller.start_session(self.current_user.id, mode, duration)
        
        if hasattr(self, 'flow_orb') and self.flow_orb.winfo_exists():
            self.flow_orb.destroy()
        self.flow_orb = FlowOrb(self)
        self.flow_orb.lift()

    def update_realtime(self, state, markov, time_left, block_stats=None):
        if hasattr(self, 'flow_orb') and self.flow_orb.winfo_exists():
            self.after(0, self.flow_orb.update_state, state)
            
        if hasattr(self, 'realtime_ui') and self.realtime_ui.winfo_exists():
            # Pass the session mode to the UI
            mode = self.controller.session.mode if self.controller and self.controller.session else "Interactive Mode"
            self.after(0, self.realtime_ui.update_data, state, markov, time_left, block_stats, mode)

    def stop_session(self):
        if self.controller:
            self.controller.stop_session()

    def session_complete(self, session):
        if hasattr(self, 'flow_orb') and self.flow_orb.winfo_exists():
            self.flow_orb.destroy()
        
        # Calculate final stability ratio for the Report UI
        total = max(1, len(session.state_history))
        quality = (session.state_history.count("STABLE") / total) * 100
        report_data = {"quality": quality}
        
        self.after(0, self._show_report, session, report_data)

    def _show_report(self, session, report_data):
        self._clear_container()
        ReportUI(self.container, report_data, session, self.show_session_setup).pack(fill="both", expand=True)

if __name__ == "__main__":
    init_db()
    ctk.set_appearance_mode("dark")
    app = App()
    app.mainloop()