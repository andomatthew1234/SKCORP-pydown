import tkinter as tk
from tkinter import messagebox, ttk
import urllib.request
import subprocess
import os
import tempfile
import threading

# ---------------------------------------------------------
# CONFIGURATION
# Add your apps and the RAW GitHub links to their installers here.
# To get a raw link, go to the file on GitHub and click "Raw".
# ---------------------------------------------------------
APPS_CONFIG = {
    "Awesome App 1": "https://raw.githubusercontent.com/YourUsername/Repo1/main/install.bat",
    "Super Tool 2": "https://raw.githubusercontent.com/YourUsername/Repo2/main/install.bat",
    "Retro Game 3": "https://raw.githubusercontent.com/YourUsername/Repo3/main/setup.exe"
}

class InstallerHub:
    def __init__(self, root):
        self.root = root
        self.root.title("App Installer Hub")
        self.root.geometry("400x250")
        self.root.resizable(False, False)

        # Title Label
        self.title_label = ttk.Label(
            root, 
            text="Select an application to install:", 
            font=("Arial", 12, "bold")
        )
        self.title_label.pack(pady=20)

        # Dropdown Menu for App Selection
        self.selected_app = tk.StringVar()
        self.app_selector = ttk.Combobox(
            root, 
            textvariable=self.selected_app, 
            values=list(APPS_CONFIG.keys()),
            state="readonly",
            width=30
        )
        self.app_selector.pack(pady=10)
        if APPS_CONFIG:
            self.app_selector.current(0) # Select the first app by default

        # Install Button
        self.install_button = ttk.Button(
            root, 
            text="Download & Install", 
            command=self.start_installation_thread
        )
        self.install_button.pack(pady=20)

        # Status Label
        self.status_label = ttk.Label(root, text="Ready.", foreground="gray")
        self.status_label.pack(side=tk.BOTTOM, pady=10)

    def start_installation_thread(self):
        """Runs the download process in a separate thread to keep the UI responsive."""
        app_name = self.selected_app.get()
        if not app_name:
            messagebox.showwarning("Warning", "Please select an app first.")
            return

        # Disable button to prevent multiple clicks
        self.install_button.config(state="disabled")
        self.status_label.config(text=f"Fetching {app_name} from GitHub...", foreground="blue")
        
        thread = threading.Thread(target=self.process_installation, args=(app_name,))
        thread.start()

    def process_installation(self, app_name):
        url = APPS_CONFIG[app_name]
        
        # Determine the file extension from the URL (.bat, .exe, etc.)
        filename = url.split("/")[-1]
        
        # Use the system's temporary directory to avoid cluttering the user's folders
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, filename)

        try:
            # Step A & B: Fetch and Download
            urllib.request.urlretrieve(url, file_path)
            
            self.root.after(0, lambda: self.status_label.config(text=f"Running installer for {app_name}...", foreground="orange"))
            
            # Step C: Run the installer
            # Shell=True is often needed for .bat files on Windows
            is_bat = filename.lower().endswith(".bat")
            subprocess.run([file_path], shell=is_bat, check=True)

            self.root.after(0, self.installation_success)

        except urllib.error.URLError as e:
            self.root.after(0, lambda: self.installation_error(f"Download failed: {e}"))
        except subprocess.CalledProcessError as e:
            self.root.after(0, lambda: self.installation_error(f"Installer failed to run: {e}"))
        except Exception as e:
            self.root.after(0, lambda: self.installation_error(f"An unexpected error occurred: {e}"))

    def installation_success(self):
        self.status_label.config(text="Installation Complete!", foreground="green")
        self.install_button.config(state="normal")
        messagebox.showinfo("Success", "The application was installed successfully.")

    def installation_error(self, error_msg):
        self.status_label.config(text="Installation Failed.", foreground="red")
        self.install_button.config(state="normal")
        messagebox.showerror("Error", error_msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerHub(root)
    
    # Optional: Force the window to the front
    root.lift()
    root.attributes('-topmost', True)
    root.after_idle(root.attributes, '-topmost', False)
    
    root.mainloop()