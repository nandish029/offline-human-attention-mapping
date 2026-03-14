import customtkinter as ctk
from tkinter import messagebox
from auth.auth_service import login, register

class LoginUI(ctk.CTkFrame):
    def __init__(self, parent, on_success):
        super().__init__(parent)
        self.on_success = on_success
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="Attention Stability Tracker", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(40, 20))
        
        self.entry_user = ctk.CTkEntry(self, placeholder_text="Username", width=250)
        self.entry_user.pack(pady=10)
        
        self.entry_pass = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=250)
        self.entry_pass.pack(pady=10)
        
        ctk.CTkButton(self, text="Login", width=250, command=self._login_user).pack(pady=(20, 10))
        ctk.CTkButton(self, text="Register", width=250, fg_color="transparent", border_width=2, text_color=("gray10", "#DCE4EE"), command=self._register_user).pack(pady=5)

    def _login_user(self):
        user, err = login(self.entry_user.get(), self.entry_pass.get())
        if err: messagebox.showerror("Error", err)
        else: self.on_success(user)

    def _register_user(self):
        user, err = register(self.entry_user.get(), self.entry_pass.get())
        if err: messagebox.showerror("Error", err)
        else:
            messagebox.showinfo("Success", "Registered! Logging in...")
            self.on_success(user)