import tkinter as tk
from tkinter import messagebox, scrolledtext
import subprocess
import threading
import os
import sys
import socket
import time
import urllib.request

class AppLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 AI Desktop App Launcher")
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # Set icon color
        self.root.configure(bg="#2c3e50")
        
        # Title
        title = tk.Label(root, text="🤖 AI Operating System", font=("Arial", 18, "bold"), bg="#2c3e50", fg="white")
        title.pack(pady=20)
        
        # Subtitle
        subtitle = tk.Label(root, text="Desktop App Launcher", font=("Arial", 12), bg="#2c3e50", fg="#ecf0f1")
        subtitle.pack()
        
        # Status display
        tk.Label(root, text="Status:", font=("Arial", 10, "bold"), bg="#2c3e50", fg="white").pack(anchor="w", padx=20, pady=(20, 5))
        
        self.status_text = scrolledtext.ScrolledText(root, height=14, width=85, font=("Courier", 9), bg="#1a252f", fg="#2ecc71")
        self.status_text.pack(padx=20, pady=5)
        
        # Button frame
        button_frame = tk.Frame(root, bg="#2c3e50")
        button_frame.pack(pady=20)
        
        # Run button
        self.run_btn = tk.Button(button_frame, text="▶ START APP", command=self.start_app, 
                                  font=("Arial", 12, "bold"), bg="#27ae60", fg="white",
                                  padx=20, pady=10, relief="raised", bd=2, cursor="hand2")
        self.run_btn.pack(side="left", padx=5)
        
        # Kill processes button
        self.kill_btn = tk.Button(button_frame, text="🔄 KILL ALL PROCESSES", command=self.kill_all, 
                                   font=("Arial", 10, "bold"), bg="#3498db", fg="white",
                                   padx=15, pady=10, relief="raised", bd=2, cursor="hand2")
        self.kill_btn.pack(side="left", padx=5)
        
        self.backend_process = None
        self.frontend_process = None
        self.running = False
        
    def log(self, message):
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.root.update()
        
    def port_in_use(self, port):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            result = sock.connect_ex(('127.0.0.1', port))
            return result == 0
        finally:
            sock.close()
        
    def start_app(self):
        if self.running:
            messagebox.showwarning("Already Running", "App is already running!")
            return
            
        self.status_text.delete(1.0, tk.END)
        self.log("🔍 Checking environment...")
        
        # Get the script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        venv_path = os.path.join(script_dir, ".venv", "Scripts", "python.exe")
        
        if not os.path.exists(venv_path):
            self.log("❌ ERROR: Python virtual environment not found!")
            self.log("Please run INSTALL_ONLY.bat first.")
            messagebox.showerror("Setup Required", "Virtual environment missing. Run INSTALL_ONLY.bat first.")
            return
        
        self.log("✅ Environment ready")
        self.log("📦 Checking Node modules...")
        
        node_modules = os.path.join(script_dir, "node_modules")
        if not os.path.exists(node_modules):
            self.log("📥 Installing npm packages (this may take a moment)...")
            try:
                result = subprocess.run(["npm", "install"], cwd=script_dir, capture_output=True, text=True, timeout=300)
                if result.returncode != 0:
                    self.log(f"❌ npm install failed!")
                    self.log(result.stderr[:500])
                    messagebox.showerror("Error", "Failed to install npm packages")
                    return
                self.log("✅ Packages installed")
            except Exception as e:
                self.log(f"❌ Error: {str(e)}")
                return
        else:
            self.log("✅ Packages ready")
        
        # Check for port conflicts
        self.log("\n🔍 Checking ports...")
        if self.port_in_use(5173):
            self.log("⚠️  Port 5173 already in use. Killing existing processes...")
            os.system("taskkill /F /IM node.exe 2>nul")
            os.system("taskkill /F /IM npm.exe 2>nul")
            os.system("taskkill /F /IM electron.exe 2>nul")
            time.sleep(1)
        
        self.log("\n🚀 Starting backend and frontend...")
        self.log("📍 Frontend URL: http://localhost:5173")
        self.log("⏳ Please wait, this may take 20-30 seconds...")
        self.log("-" * 80)
        
        self.running = True
        self.run_btn.config(state="disabled")
        
        # Run in background thread
        thread = threading.Thread(target=self.run_app_thread, daemon=True)
        thread.start()
        
    def run_app_thread(self):
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            
            # Start backend in the background so the launcher does not get stuck on a shell window.
            ps_script = os.path.join(script_dir, "scripts", "start_background.ps1")
            self.backend_process = subprocess.Popen(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_script],
                cwd=script_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.log("✅ Backend process started")
            self.log("⏳ Waiting for backend health check...")

            backend_ready = False
            for _ in range(30):
                try:
                    with urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=2) as response:
                        if response.status == 200:
                            backend_ready = True
                            break
                except Exception:
                    time.sleep(1)

            if not backend_ready:
                self.log("❌ Backend did not become ready in time.")
                return
            
            # Start frontend
            self.log("🔄 Starting frontend (npm run dev)...")
            self.frontend_process = subprocess.Popen(
                ["cmd.exe", "/c", "npm", "run", "dev"],
                cwd=script_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.log("✅ Frontend process started")
            self.log("🪟 The desktop window should open once Vite finishes loading.")

            while self.running and self.frontend_process.poll() is None:
                time.sleep(1)

            if self.frontend_process.returncode not in (None, 0):
                self.log(f"❌ Frontend exited with code {self.frontend_process.returncode}")
                
        except Exception as e:
            self.log(f"❌ Error running app: {str(e)}")
        finally:
            self.running = False
            self.run_btn.config(state="normal")
            self.log("\n⏹ App stopped")
    
    def kill_all(self):
        self.log("\n🔄 Killing all processes...")
        self.running = False
        
        try:
            if self.backend_process and self.backend_process.poll() is None:
                self.backend_process.terminate()
                self.log("✅ Backend terminated")
        except:
            pass
        
        try:
            if self.frontend_process and self.frontend_process.poll() is None:
                self.frontend_process.terminate()
                self.log("✅ Frontend terminated")
        except:
            pass
        
        # Force kill any lingering processes
        os.system("taskkill /F /IM node.exe 2>nul")
        os.system("taskkill /F /IM npm.exe 2>nul")
        os.system("taskkill /F /IM electron.exe 2>nul")
        
        self.run_btn.config(state="normal")
        self.log("✅ All processes killed. Ready to start again.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppLauncher(root)
    root.mainloop()
