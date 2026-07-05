import tkinter as tk
from tkinter import messagebox, ttk
import urllib.request
import json
import subprocess
import os
import tempfile
import threading
import sys

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
# The base raw URL to your GitHub 'apps' folder (using the 'main' branch)
REPO_RAW_BASE = "https://raw.githubusercontent.com/andomatthew1234/SKCORP-pydown/main/apps/"
JSON_URL = REPO_RAW_BASE + "apps.json"

class InstallerHub:
    def __init__(self, root):
        self.root = root
        self.root.title("SKCORP Installer Hub")
        self.root.geometry("450x250")
        self.root.resizable(False, False)

        self.apps_data = {}

        # --- UI Elements ---
        self.title_label = ttk.Label(
            root, 
            text="Fetching app list from GitHub...", 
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

        self.install_button = ttk.Button(
            root, 
            text="Download & Install", 
            command=self.start_installation, 
            state="disabled"
        )
        self.install_button.pack(pady=20)

        self.status_label = ttk.Label(root, text="Connecting...", foreground="gray")
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        # Trigger the JSON fetch in the background immediately
        threading.Thread(target=self.fetch_app_list, daemon=True).start()

    def fetch_app_list(self):
        """Fetches and parses apps.json from the GitHub repo."""
        try:
            with urllib.request.urlopen(JSON_URL) as response:
                data = response.read().decode('utf-8')
                self.apps_data = json.loads(data)
            
            # Safely update the UI from the background thread
            self.root.after(0, self.update_ui_with_apps)
        
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text="Failed to load app list.", foreground="red"))
            self.root.after(0, lambda: messagebox.showerror("Network Error", f"Could not fetch apps.json from GitHub:\n{e}"))

    def update_ui_with_apps(self):
        """Populates the dropdown menu once the JSON is loaded."""
        app_names = list(self.apps_data.keys())
        self.app_selector['values'] = app_names
        
        if app_names:
            self.app_selector.current(0)
            self.app_selector.config(state="readonly")
            self.install_button.config(state="normal")
        
        self.title_label.config(text="Select an application to install:")
        self.status_label.config(text="Ready.", foreground="green")

    def start_installation(self):
        """Disables UI and starts the download/install thread."""
        app_name = self.selected_app.get()
        if not app_name:
            return

        self.install_button.config(state="disabled")
        self.app_selector.config(state="disabled")
        
        threading.Thread(target=self.process_installation, args=(app_name,), daemon=True).start()

    def process_installation(self, app_name):
        """Handles downloading and silent execution."""
        filename = self.apps_data[app_name]
        download_url = REPO_RAW_BASE + filename
        
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, filename)

        try:
            # --- Step A & B: Fetch and Download ---
            self.root.after(0, lambda: self.status_label.config(text=f"Downloading {filename}...", foreground="blue"))
            urllib.request.urlretrieve(download_url, file_path)
            
            # --- Step C: Execute Silently ---
            self.root.after(0, lambda: self.status_label.config(text=f"Installing {app_name} silently...", foreground="orange"))
            
            # Use CREATE_NO_WINDOW flag on Windows to hide the command prompt
            if sys.platform == "win32":
                CREATE_NO_WINDOW = 0x08000000
                subprocess.run(
                    [file_path], 
                    shell=True, 
                    check=True, 
                    creationflags=CREATE_NO_WINDOW
                )
            else:
                subprocess.run([file_path], shell=True, check=True)

            self.root.after(0, self.installation_success)

        except urllib.error.URLError as e:
            self.root.after(0, lambda: self.installation_error(f"Download failed: {e}"))
        except subprocess.CalledProcessError as e:
            self.root.after(0, lambda: self.installation_error(f"Installer script returned an error: {e}"))
        except Exception as e:
            self.root.after(0, lambda: self.installation_error(f"An unexpected error occurred: {e}"))

    def installation_success(self):
        self.status_label.config(text="Installation Complete!", foreground="green")
        self.reset_ui()
        messagebox.showinfo("Success", "The application was installed successfully in the background.")

    def installation_error(self, error_msg):
        self.status_label.config(text="Installation Failed.", foreground="red")
        self.reset_ui()
        messagebox.showerror("Error", error_msg)

    def reset_ui(self):
        self.install_button.config(state="normal")
        self.app_selector.config(state="readonly")

if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerHub(root)
    root.mainloop()