import tkinter as tk
from tkinter import messagebox, ttk
import urllib.request
import json
import subprocess
import os
import sys
import tempfile
import threading
import shutil
import winreg

# Auto-install pywin32 if missing, as it is required for shortcuts
try:
    import win32com.client
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "pywin32", "--quiet"], check=True)
    import win32com.client

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
REPO_RAW_BASE = "https://raw.githubusercontent.com/andomatthew1234/SKCORP-pydown/main/apps/"
JSON_URL = REPO_RAW_BASE + "apps.json"

def get_desktop_path():
    """Dynamically fetches the exact desktop path, handling OneDrive overrides."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders")
        desktop, _ = winreg.QueryValueEx(key, "Desktop")
        return os.path.expandvars(desktop)
    except Exception:
        return os.path.join(os.environ["USERPROFILE"], "Desktop")

def resolve_path(path_str):
    """Replaces placeholders with actual system paths."""
    if not path_str:
        return ""
    return path_str.replace("{DESKTOP}", get_desktop_path()).replace("{USERPROFILE}", os.environ["USERPROFILE"])

class InstallerHub:
    def __init__(self, root):
        self.root = root
        self.root.title("SKCORP Application Hub")
        self.root.geometry("450x300")
        self.root.resizable(False, False)

        self.apps_data = {}

        # --- UI Elements ---
        self.title_label = ttk.Label(
            root, 
            text="Fetching app matrix from GitHub...", 
            font=("Arial", 11, "bold")
        )
        self.title_label.pack(pady=20)

        self.selected_app = tk.StringVar()
        self.app_selector = ttk.Combobox(
            root, 
            textvariable=self.selected_app, 
            state="disabled", 
            width=35
        )
        self.app_selector.pack(pady=10)

        # Button Frame
        self.button_frame = tk.Frame(root)
        self.button_frame.pack(pady=15)

        self.install_button = ttk.Button(
            self.button_frame, 
            text="Install / Repair", 
            command=self.start_installation, 
            state="disabled"
        )
        self.install_button.grid(row=0, column=0, padx=10)

        self.uninstall_button = ttk.Button(
            self.button_frame, 
            text="Uninstall App", 
            command=self.start_uninstallation, 
            state="disabled"
        )
        self.uninstall_button.grid(row=0, column=1, padx=10)

        self.status_label = ttk.Label(root, text="Connecting...", foreground="gray")
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        # Fetch data immediately
        threading.Thread(target=self.fetch_app_list, daemon=True).start()

    def fetch_app_list(self):
        try:
            with urllib.request.urlopen(JSON_URL) as response:
                data = response.read().decode('utf-8')
                self.apps_data = json.loads(data)
            self.root.after(0, self.update_ui_with_apps)
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text="Failed to load app list.", foreground="red"))
            self.root.after(0, lambda: messagebox.showerror("Network Error", f"Could not fetch apps.json:\n{e}"))

    def update_ui_with_apps(self):
        app_names = list(self.apps_data.keys())
        self.app_selector['values'] = app_names
        
        if app_names:
            self.app_selector.current(0)
            self.app_selector.config(state="readonly")
            self.install_button.config(state="normal")
            self.uninstall_button.config(state="normal")
        
        self.title_label.config(text="Select an application:")
        self.status_label.config(text="Ready.", foreground="green")

    # ---------------------------------------------------------
    # INSTALLATION LOGIC
    # ---------------------------------------------------------
    def start_installation(self):
        app_name = self.selected_app.get()
        if not app_name: return
        self.set_ui_state("disabled")
        threading.Thread(target=self.process_installation, args=(app_name,), daemon=True).start()

    def process_installation(self, app_name):
        app_info = self.apps_data[app_name]
        filename = app_info["script"]
        download_url = REPO_RAW_BASE + filename
        
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, filename)

        try:
            # Step A & B: Download
            self.root.after(0, lambda: self.status_label.config(text=f"Downloading {filename}...", foreground="blue"))
            urllib.request.urlretrieve(download_url, file_path)
            
            # Step C: Execute Silently
            self.root.after(0, lambda: self.status_label.config(text=f"Installing {app_name} silently...", foreground="orange"))
            
            if sys.platform == "win32":
                CREATE_NO_WINDOW = 0x08000000
                subprocess.run([file_path], shell=True, check=True, creationflags=CREATE_NO_WINDOW)
            else:
                subprocess.run([file_path], shell=True, check=True)

            # Step D: Create Start Menu Shortcut via pywin32
            self.root.after(0, lambda: self.status_label.config(text="Building Start Menu shortcuts...", foreground="orange"))
            self.create_start_menu_shortcut(app_name, app_info)

            self.root.after(0, self.installation_success)

        except Exception as e:
            self.root.after(0, lambda: self.operation_error(f"Installation error: {e}"))

    def create_start_menu_shortcut(self, app_name, app_info):
        start_menu_dir = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\SKCORP")
        os.makedirs(start_menu_dir, exist_ok=True)
        
        shortcut_path = os.path.join(start_menu_dir, f"{app_name}.lnk")
        target_path = resolve_path(app_info["target"])
        working_dir = resolve_path(app_info["install_dir"])

        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_path)
        
        # If the target is a .py file, route it through pythonw to avoid command prompt ghosting
        if target_path.lower().endswith('.py'):
            shortcut.TargetPath = "pythonw.exe"
            shortcut.Arguments = f'"{target_path}"'
        else:
            shortcut.TargetPath = target_path
            
        shortcut.WorkingDirectory = working_dir
        shortcut.Save()

    def installation_success(self):
        self.status_label.config(text="Installation Complete!", foreground="green")
        self.set_ui_state("normal")
        messagebox.showinfo("Success", "The application was installed successfully.")

    # ---------------------------------------------------------
    # UNINSTALLATION LOGIC
    # ---------------------------------------------------------
    def start_uninstallation(self):
        app_name = self.selected_app.get()
        if not app_name: return
        
        confirm = messagebox.askyesno("Confirm Uninstall", f"Are you sure you want to completely remove {app_name}?")
        if confirm:
            self.set_ui_state("disabled")
            threading.Thread(target=self.process_uninstallation, args=(app_name,), daemon=True).start()

    def process_uninstallation(self, app_name):
        app_info = self.apps_data[app_name]
        
        install_dir = resolve_path(app_info["install_dir"])
        desktop_lnk = resolve_path(app_info.get("desktop_lnk", ""))
        start_menu_lnk = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\SKCORP", f"{app_name}.lnk")

        try:
            self.root.after(0, lambda: self.status_label.config(text=f"Removing {app_name} files...", foreground="red"))
            
            # 1. Remove Directory
            if os.path.exists(install_dir):
                shutil.rmtree(install_dir)
                
            # 2. Remove Start Menu Shortcut
            if os.path.exists(start_menu_lnk):
                os.remove(start_menu_lnk)
                
            # 3. Remove Desktop Shortcut (if applicable)
            if desktop_lnk and os.path.exists(desktop_lnk):
                os.remove(desktop_lnk)
                
            self.root.after(0, self.uninstallation_success)
            
        except Exception as e:
            self.root.after(0, lambda: self.operation_error(f"Uninstall error: {e}"))

    def uninstallation_success(self):
        self.status_label.config(text="Uninstallation Complete.", foreground="green")
        self.set_ui_state("normal")
        messagebox.showinfo("Success", "The application has been removed from your system.")

    def operation_error(self, error_msg):
        self.status_label.config(text="Operation Failed.", foreground="red")
        self.set_ui_state("normal")
        messagebox.showerror("Error", error_msg)

    def set_ui_state(self, state):
        self.install_button.config(state=state)
        self.uninstall_button.config(state=state)
        self.app_selector.config(state="readonly" if state == "normal" else "disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerHub(root)
    root.mainloop()