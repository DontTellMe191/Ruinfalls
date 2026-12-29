import os, threading, subprocess, uuid, urllib.request, json
from tkinter import *
import customtkinter as ctk
import minecraft_launcher_lib as mclib

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
MINECRAFT_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), ".ruinfalls")
MC_VERSION = "1.21.4"
AUTO_MODS = ["vulkanmod", "lithium", "ferrite-core", "axolotlclient"]

class RuinFallsLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ruin Falls Client - Lunar & Vulkan Edition")
        self.geometry("820x480")
        self.resizable(False, False)
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#0d1017")
        self.sidebar.pack(side="left", fill="y")
        ctk.CTkLabel(self.sidebar, text="RUIN FALLS", font=ctk.CTkFont(size=26, weight="bold"), text_color="#38bdf8").pack(pady=(35, 2))
        ctk.CTkLabel(self.sidebar, text="CRACKED * VULKAN * PVP", font=ctk.CTkFont(size=10, weight="bold"), text_color="#64748b").pack(pady=(0, 24))
        ctk.CTkLabel(self.sidebar, text="OFFLINE USERNAME", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94a3b8").pack(anchor="w", padx=22)
        self.username_entry = ctk.CTkEntry(self.sidebar, width=176, height=36, fg_color="#161b26", border_color="#1e293b")
        self.username_entry.insert(0, "RuinPlayer")
        self.username_entry.pack(pady=(4, 18))
        self.ram_value = 3
        self.ram_label = ctk.CTkLabel(self.sidebar, text=f"ALLOCATED RAM: {self.ram_value} GB", font=ctk.CTkFont(size=10, weight="bold"), text_color="#94a3b8")
        self.ram_label.pack(anchor="w", padx=22)
        self.ram_slider = ctk.CTkSlider(self.sidebar, from_=2, to=6, number_of_steps=4, width=176, command=self.update_ram)
        self.ram_slider.set(3)
        self.ram_slider.pack(pady=(6, 24))
        ctk.CTkButton(self.sidebar, text="OPEN MODS FOLDER", width=176, height=34, font=ctk.CTkFont(size=11, weight="bold"), fg_color="#1e293b", hover_color="#334155", command=self.open_mods_folder).pack(pady=6)
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#131722")
        self.main_frame.pack(side="right", fill="both", expand=True)
        self.card = ctk.CTkFrame(self.main_frame, corner_radius=14, fg_color="#191f2e", border_width=1, border_color="#263045")
        self.card.pack(pady=(38, 22), padx=35, fill="x")
        ctk.CTkLabel(self.card, text="RUIN FALLS CLIENT (1.21.4 VULKAN)", font=ctk.CTkFont(size=20, weight="bold"), text_color="#f8fafc").pack(pady=(22, 8))
        ctk.CTkLabel(self.card, text="* 100% Cracked / Offline Ready (No Microsoft Login Required)\n* Auto-Installs VulkanMod + Lithium + FerriteCore for Max FPS\n* Includes AxolotlClient (Right-Shift Lunar/Badlion PvO Mod Menu)", font=ctk.CTkFont(size=12), text_color="#94a3b8", justify="left").pack(pady=(4, 22), padx=24)
        self.status_label = ctk.CTkLabel(self.main_frame, text="Ready to Launch", font=ctk.CTkFont(size=12, weight="bold"), text_color="#38bdf8")
        self.status_label.pack(pady=(6, 6))
        self.progress = ctk.CTkProgressBar(self.main_frame, width=440, height=10, progress_color="#2563eb")
        self.progress.set(0)
        self.progress.pack(pady=(0, 22))
        self.play_btn = ctk.CTkButton(self.main_frame, text="LAUNCH RUIN FALLS", width=310, height=56, corner_radius=12, font=ctk.CTkFont(size=19, weight="bold"), fg_color="#2563eb", hover_color="#1d4ed8", command=self.start_launch_thread)
        self.play_btn.pack(pady=6)
    def update_ram(self, val):
        self.ram_value = int(val)
        self.ram_label.configure(text=f"ALLCATED RAM: {self.ram_value} GB")
    def open_mods_folder(self):
        p = os.path.join(MINECRAFT_DIR, "mods")
        os.makedirs(p, exist_ok=True)
        if os.name == "nt": os.startfile(p)
    def set_status(self, t): self.status_label.configure(text=t)
    def download_modshream(self, mods_dir):
        base = "https://api." + "modrinth.com/v2/project/"
        for slug in AUTO_MODS:
            if any(slug.replace("-","") in f.lower().replace("-","") for f in os.listdir(mods_dir)): continue
            self.after(0, self.set_status, f"Downloading {slug}...")
            url = f"{base}{slug}/version?loaders=[%22fabric%22]&game_versions=[%22{MC_VERSION}%22]"
            req = urllib.request.Request(url, headers={"User-Agent": "RuinFallsLauncher/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                vers = json.loads(resp.read().decode())
                if vers and vers[0]["files"]:
                    fi = vers[0]["files"][0]
                    urllib.request.urlretrieve(fi["url"], os.path.join(mods_dir, fi["filename"]))
    def start_launch_thread(self):
        self.play_btn.configure(state="disabled", text="PREPARING CLIENT...")
        threading.Thread(target=self.launch_game, daemon=True).start()
    def launch_game(self):
        try:
            mods_dir = os.path.join(MINECRAFT_DIR, "mods")
            os.makedirs(mods_dir, exist_ok=True)
            cb = {"setStatus": lambda s: self.after(0, self.set_status, s), "setProgress": lambda p: self.after(0, self.progress.set, min(p/100.0, 1.0)), "setMax": lambda m: None}
            self.after(0, self.set_status, f"Installing Fabric {MC_VERSION}...")
            mclib.fabric.install_fabric(MC_VERSION, MINECRAFT_DIR, callback=cb)
            self.download_modshream(mods_dir)
            installed = [v["id"] for v in mclib.utils.get_installed_versions(MINECRAFT_DIR)]
            matches = [v for v in installed if "fabric" in v.lower() and MC_VERSION in v]
            target_ver = matches[0] if matches else MC_VERSION
            user = self.username_entry.get().strip() or "RuinPlayer"
            off_uuid = str(uuid.uuid3(uuid.NAMESPACE_DNS, f"OfflinePlayer:{user}"))
            opts = {"username": user, "uuid": off_uuid, "token": "0", "jvmArguments": [f"-Xmx{self.ram_value}G", f"-Xms{min(self.ram_value, 2)}G", "-XX:+UseG1GC"]}
            self.after(0, self.set_status, "Launching Ruin Falls...")
            cmd = mclib.command.get_minecraft_command(target_ver, MINECRAFT_DIR, opts)
            subprocess.Popen(cmd, cwd=MINECRAFT_DIR)
            self.after(0, self.set_status, "Ruin Falls is Running! (Press Right-Shift in-game)")
        except Exception as e:
            self.after(0, self.set_status, f"Error: {str(e)[:60]}")
        finally:
            self.after(0, lambda: self.play_btn.configure(state="normal", text="LAUNCH RUIN FALLS"))

if __name__ == "__main__":
    RuinFallsLauncher().mainloop()
