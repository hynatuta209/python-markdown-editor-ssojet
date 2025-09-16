"""
Login Window for SSOJet Authentication
"""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from auth import auth

class LoginWindow:
    """Login window for SSOJet authentication"""
    
    def __init__(self, parent=None, on_success=None):
        self.parent = parent
        self.on_success = on_success
        self.root = None
        self.is_authenticating = False
        
    def show(self):
        """Show the login window"""
        self.root = tk.Toplevel(self.parent) if self.parent else tk.Tk()
        self.root.title("Markdown Editor - Login")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Make sure window is on top and visible
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after_idle(lambda: self.root.attributes('-topmost', False))
        
        # Configure styles
        self.setup_styles()
        
        # Create UI
        self.create_ui()
        
        # Make it modal
        if self.parent:
            self.root.transient(self.parent)
            self.root.grab_set()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
        
        # Focus on window
        self.root.focus_force()
        
        print(f"Login window created and should be visible at position: {self.root.winfo_x()}, {self.root.winfo_y()}")
        
        return self.root
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = 500
        height = 400
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def setup_styles(self):
        """Setup custom styles"""
        style = ttk.Style()
        
        # Configure button style
        style.configure("Login.TButton",
                       font=("Arial", 12, "bold"),
                       padding=10)
        
        # Configure label styles
        style.configure("Title.TLabel",
                       font=("Arial", 20, "bold"),
                       foreground="#2c3e50")
        
        style.configure("Subtitle.TLabel",
                       font=("Arial", 11),
                       foreground="#7f8c8d")
    
    def create_ui(self):
        """Create the login UI"""
        main_frame = ttk.Frame(self.root, padding="40")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Logo/Icon area (you can add an icon here)
        icon_frame = ttk.Frame(main_frame)
        icon_frame.pack(pady=(0, 30))
        
        # Title
        title_label = ttk.Label(icon_frame, 
                               text="Markdown Editor", 
                               style="Title.TLabel")
        title_label.pack()
        
        subtitle_label = ttk.Label(icon_frame, 
                                  text="Please sign in to continue", 
                                  style="Subtitle.TLabel")
        subtitle_label.pack(pady=(5, 0))
        
        # Login form
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20, fill=tk.X)
        
        # Info text
        info_text = ("Welcome to the Markdown Editor!\n\n"
                    "This application requires authentication through SSOJet.\n"
                    "Click the login button below to authenticate using your\n"
                    "SSOJet credentials in your default web browser.")
        
        info_label = ttk.Label(form_frame, 
                              text=info_text,
                              justify=tk.CENTER,
                              font=("Arial", 10))
        info_label.pack(pady=(0, 30))
        
        # Login button
        self.login_button = ttk.Button(form_frame,
                                      text="Login with SSOJet",
                                      command=self.start_login,
                                      style="Login.TButton")
        self.login_button.pack(pady=10, padx=50, fill=tk.X)
        
        # Status label
        self.status_label = ttk.Label(form_frame, 
                                     text="",
                                     foreground="#e74c3c",
                                     font=("Arial", 9))
        self.status_label.pack(pady=(10, 0))
        
        # Progress bar (initially hidden)
        self.progress_frame = ttk.Frame(form_frame)
        self.progress_frame.pack(pady=10, fill=tk.X)
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, 
                                           mode='indeterminate')
        self.progress_bar.pack(fill=tk.X, padx=20)
        
        self.progress_label = ttk.Label(self.progress_frame,
                                       text="Authenticating...",
                                       font=("Arial", 9),
                                       foreground="#3498db")
        self.progress_label.pack(pady=(5, 0))
        
        # Hide progress initially
        self.progress_frame.pack_forget()
        
        # Footer
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(20, 0))
        
        footer_label = ttk.Label(footer_frame,
                                text="Powered by SSOJet Authentication",
                                font=("Arial", 8),
                                foreground="#95a5a6")
        footer_label.pack()
    
    def start_login(self):
        """Start the login process"""
        if self.is_authenticating:
            return
        
        self.is_authenticating = True
        self.login_button.config(state="disabled")
        self.status_label.config(text="")
        
        # Initialize auth result flags
        self.auth_success = None
        self.auth_error = None
        
        # Show progress
        self.progress_frame.pack(pady=10, fill=tk.X)
        self.progress_bar.start(10)
        
        # Start authentication in separate thread
        auth_thread = threading.Thread(target=self.authenticate)
        auth_thread.daemon = True
        auth_thread.start()
        
        # Start polling for results
        self.check_auth_result()
    
    def check_auth_result(self):
        """Poll for authentication result"""
        if self.auth_success is not None:
            # Authentication completed
            if self.auth_success:
                self.on_auth_complete(True)
            else:
                self.on_auth_error(self.auth_error or "Authentication failed")
        else:
            # Still waiting, check again in 500ms
            self.root.after(500, self.check_auth_result)
    
    def authenticate(self):
        """Perform authentication"""
        success = False
        error_msg = None
        
        try:
            success = auth.start_auth_flow()
        except Exception as e:
            error_msg = str(e)
            print(f"Authentication error: {e}")
        
        # Use a flag to communicate with main thread
        if success:
            self.auth_success = True
        else:
            self.auth_success = False
            self.auth_error = error_msg or "Authentication failed"
    
    def on_auth_complete(self, success):
        """Handle authentication completion"""
        self.is_authenticating = False
        self.progress_bar.stop()
        self.progress_frame.pack_forget()
        self.login_button.config(state="normal")
        
        if success:
            self.status_label.config(text="Login successful!", 
                                   foreground="#27ae60")
            
            # Close login window and call success callback
            self.root.after(1000, self.close_and_success)
        else:
            self.status_label.config(text="Login failed. Please try again.", 
                                   foreground="#e74c3c")
    
    def on_auth_error(self, error_msg):
        """Handle authentication error"""
        self.is_authenticating = False
        self.progress_bar.stop()
        self.progress_frame.pack_forget()
        self.login_button.config(state="normal")
        
        self.status_label.config(text=f"Error: {error_msg}", 
                               foreground="#e74c3c")
        
        messagebox.showerror("Authentication Error", 
                           f"Failed to authenticate: {error_msg}")
    
    def close_and_success(self):
        """Close window and call success callback"""
        if self.on_success:
            self.on_success()
        
        # Always destroy the window, don't quit the main loop
        self.root.destroy()
    
    def on_window_close(self):
        """Handle window close event"""
        if self.is_authenticating:
            if messagebox.askquestion("Cancel Login", 
                                    "Authentication is in progress. Cancel login?") == "yes":
                self.root.destroy()
        else:
            self.root.destroy()

def show_login_window(parent=None, on_success=None):
    """Show login window"""
    login_window = LoginWindow(parent, on_success)
    return login_window.show()