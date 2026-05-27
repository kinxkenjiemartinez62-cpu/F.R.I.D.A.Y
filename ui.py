import os
import threading
import time
import math
import ctypes
from datetime import datetime
from tkinter import filedialog
import customtkinter as ctk
from customtkinter import CTkFrame, CTkLabel, CTkButton, CTkTextbox
from animations import VisualEffects
from system_control import SystemMonitor

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class FridayUI(ctk.CTk):
    """Create the futuristic FRIDAY interface and manage user interaction."""

    def __init__(self, ai_engine, command_processor, monitor: SystemMonitor):
        super().__init__()
        self.ai_engine = ai_engine
        self.command_processor = command_processor
        self.monitor = monitor
        self.voice_agent = None
        self.fullscreen = True
        
        # UI customization settings
        self.neon_colors = ["#00FF00", "#00FFFF", "#FF00FF", "#FFD700", "#FF0080"]
        self.current_color_index = 0
        self.strobe_speed = 200  # milliseconds
        self.neon_glow_intensity = 0
        self.strobing_enabled = True
        self.strobe_counter = 0
        
        # View management
        self.current_view = "chat"  # chat, credits, settings
        self.view_widgets = {}

        self.title("FRIDAY AI Interface")
        self.geometry("900x600")
        self.minsize(800, 600)
        self.configure(fg_color="#050A12")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_header()
        self._build_main_area()
        self._build_bottom_panel()
        self._build_overlay()

        self.attributes("-fullscreen", True)

        self.after(100, self.update_time)
        self.after(1000, self.update_system_readouts)
        self.after(200, self._start_animations)

    def register_voice(self, voice_agent):
        self.voice_agent = voice_agent

    def _draw_happy_face_logo(self, canvas, cx, cy, radius):
        """Draw an animated blue happy face logo."""
        # Head circle
        canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill="#00D9FF", outline="#2EE5FF", width=3)
        
        # Left eye
        eye_offset = 15
        eye_radius = 8
        canvas.create_oval(cx - eye_offset - eye_radius, cy - 12 - eye_radius, 
                          cx - eye_offset + eye_radius, cy - 12 + eye_radius, 
                          fill="#001a33", outline="#1A66CC", width=2)
        canvas.create_oval(cx - eye_offset - 3, cy - 12 - 3, 
                          cx - eye_offset + 3, cy - 12 + 3, 
                          fill="#00FF99", outline="")
        
        # Right eye
        canvas.create_oval(cx + eye_offset - eye_radius, cy - 12 - eye_radius, 
                          cx + eye_offset + eye_radius, cy - 12 + eye_radius, 
                          fill="#001a33", outline="#1A66CC", width=2)
        canvas.create_oval(cx + eye_offset - 3, cy - 12 - 3, 
                          cx + eye_offset + 3, cy - 12 + 3, 
                          fill="#00FF99", outline="")
        
        # Happy mouth (arc-like smile)
        canvas.create_arc(cx - 22, cy - 5, cx + 22, cy + 18, start=0, extent=180, 
                         fill="", outline="#FFD700", width=3)

    def _draw_friday_logo(self, canvas, cx, cy, radius):
        """Draw the FRIDAY logo used during boot and credits."""
        ring_color = "#58d4ff"
        fill_color = "#0a2430"

        canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, outline=ring_color, width=3)
        canvas.create_arc(cx - radius + 4, cy - radius + 4, cx + radius - 4, cy + radius - 4,
                          start=45, extent=270, style="arc", outline=ring_color, width=2)

        canvas.create_oval(cx - 5, cy - radius + 18, cx + 5, cy - radius + 28, fill=ring_color, outline="")
        canvas.create_line(cx, cy - 12, cx, cy + radius * 0.35, fill=ring_color, width=8, capstyle="round")
        canvas.create_line(cx, cy + radius * 0.05, cx - radius * 0.3, cy - radius * 0.1,
                           fill=ring_color, width=8, capstyle="round")
        canvas.create_line(cx, cy + radius * 0.05, cx + radius * 0.3, cy - radius * 0.1,
                           fill=ring_color, width=8, capstyle="round")
        canvas.create_line(cx, cy + radius * 0.2, cx - radius * 0.2, cy + radius * 0.42,
                           fill=ring_color, width=8, capstyle="round")
        canvas.create_line(cx, cy + radius * 0.2, cx + radius * 0.2, cy + radius * 0.42,
                           fill=ring_color, width=8, capstyle="round")

    def _play_boot_audio(self):
        """Play the boot sound on Windows using MCI."""
        try:
            audio_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "windows-7-startup.mp3")
            if not os.path.exists(audio_path):
                return
            winmm = ctypes.WinDLL("winmm")
            alias = "FridayBootSound"
            winmm.mciSendStringW(f"close {alias}", None, 0, None)
            winmm.mciSendStringW(f"open \"{audio_path}\" alias {alias}", None, 0, None)
            winmm.mciSendStringW(f"play {alias}", None, 0, None)
        except Exception:
            pass

    def _build_sidebar(self):
        self.sidebar = CTkFrame(self, width=260, fg_color="#07111f", corner_radius=24)
        self.sidebar.grid(row=0, column=0, sticky="nswe", padx=(20, 10), pady=20)
        self.sidebar.grid_rowconfigure(8, weight=1)

        # Happy face logo container
        logo_frame = CTkFrame(self.sidebar, width=200, height=140, fg_color="#05101a", corner_radius=20)
        logo_frame.grid(row=0, column=0, pady=(12, 20), padx=18, sticky="we")
        logo_frame.grid_propagate(False)
        
        logo_canvas = ctk.CTkCanvas(logo_frame, width=180, height=120, bg="#05101a", highlightthickness=0, bd=0)
        logo_canvas.pack(expand=True)
        self._draw_happy_face_logo(logo_canvas, 90, 60, 50)

        # Title and description
        CTkLabel(self.sidebar, text="F.R.I.D.A.Y", font=("Roboto", 24, "bold"), text_color="#2EE5FF").grid(row=1, column=0, pady=(0, 2), padx=20, sticky="w")
        CTkLabel(self.sidebar, text="Assistant", font=("Roboto", 13, "bold"), text_color="#64D4FF").grid(row=2, column=0, padx=20, sticky="w")
        CTkLabel(self.sidebar, text="Cinematic AI Engine", font=("Roboto", 11), text_color="#8AEBFF").grid(row=3, column=0, padx=20, sticky="w", pady=(6, 16))

        buttons = [
            ("Home", lambda: self._show_view("chat")),
            ("Assistant", self._dummy_action),
            ("System", self._dummy_action),
            ("Vision", self._dummy_action),
            ("Settings", self._dummy_action),
        ]
        for index, (label, command) in enumerate(buttons, start=4):
            CTkButton(self.sidebar, text=label, fg_color="#092333", hover_color="#0d3d56", text_color="#E4FBFF", corner_radius=18, height=48, command=command).grid(row=index, column=0, pady=8, padx=18, sticky="we")

        self.status_frame = CTkFrame(self.sidebar, fg_color="#06131f", corner_radius=16)
        self.status_frame.grid(row=10, column=0, padx=18, pady=20, sticky="we")
        self.status_frame.grid_columnconfigure(0, weight=1)

        self.mic_label = CTkLabel(self.status_frame, text="Mic: Offline", text_color="#54f5ff", anchor="w", font=("Roboto", 10))
        self.internet_label = CTkLabel(self.status_frame, text="Internet: Checking", text_color="#54f5ff", anchor="w", font=("Roboto", 10))
        self.ai_label = CTkLabel(self.status_frame, text="AI: Idle", text_color="#54f5ff", anchor="w", font=("Roboto", 10))
        self.temp_label = CTkLabel(self.status_frame, text="Temp: -- °C", text_color="#54f5ff", anchor="w", font=("Roboto", 10))
        self.cpu_label = CTkLabel(self.status_frame, text="CPU: --%", text_color="#54f5ff", anchor="w", font=("Roboto", 10))
        self.ram_label = CTkLabel(self.status_frame, text="RAM: --%", text_color="#54f5ff", anchor="w", font=("Roboto", 10))

        for item in (self.mic_label, self.internet_label, self.ai_label, self.temp_label, self.cpu_label, self.ram_label):
            item.pack(fill="x", padx=16, pady=3)

        # Developer credit
        dev_frame = CTkFrame(self.sidebar, fg_color="#04080f", corner_radius=12)
        dev_frame.grid(row=11, column=0, padx=18, pady=(10, 0), sticky="we")
        CTkLabel(dev_frame, text="Developer: @kenjie2cool4school", font=("Roboto", 9), text_color="#5FB3FF").pack(padx=12, pady=8)

    def _build_header(self):
        self.header = CTkFrame(self, height=110, fg_color="#07101d", corner_radius=0)
        self.header.grid(row=0, column=1, sticky="new", padx=(0, 20), pady=(20, 0))
        self.header.grid_columnconfigure(0, weight=1)

        self.time_label = CTkLabel(self.header, text="00:00", font=("Roboto", 34, "bold"), text_color="#6bf2ff")
        self.date_label = CTkLabel(self.header, text="Initializing...", font=("Roboto", 12), text_color="#A4E8FF")
        self.status_chip = CTkLabel(self.header, text="Booting", fg_color="#0d2434", text_color="#73f0ff", corner_radius=16, padx=18, pady=10)
        self.fullscreen_button = CTkButton(self.header, text="Window" if self.fullscreen else "Fullscreen", command=self.toggle_fullscreen, width=120, corner_radius=20)

        self.time_label.grid(row=0, column=0, sticky="w", padx=28, pady=(18, 0))
        self.date_label.grid(row=1, column=0, sticky="w", padx=28)
        self.status_chip.grid(row=0, column=1, rowspan=2, padx=12, pady=16)
        self.fullscreen_button.grid(row=0, column=2, rowspan=2, padx=18, pady=16)

    def _build_main_area(self):
        self.main_frame = CTkFrame(self, fg_color="#07101f", corner_radius=24)
        self.main_frame.grid(row=1, column=1, sticky="nswe", padx=(0, 20), pady=(10, 20))
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=0)

        # ========== CHAT VIEW ==========
        self.chat_view = CTkFrame(self.main_frame, fg_color="#07101f", corner_radius=24)
        self.chat_view.grid(row=0, column=0, sticky="nswe", padx=20, pady=20)
        self.chat_view.grid_columnconfigure(0, weight=1)
        self.chat_view.grid_rowconfigure(0, weight=1)
        self.chat_view.grid_rowconfigure(1, weight=0)

        # Canvas panel
        self.canvas_panel = CTkFrame(self.chat_view, fg_color="#08121d", corner_radius=24)
        self.canvas_panel.grid(row=0, column=0, sticky="nswe", padx=0, pady=(0, 15))
        self.canvas_panel.grid_rowconfigure(0, weight=1)
        self.canvas_panel.grid_columnconfigure(0, weight=1)

        self.hud_canvas = ctk.CTkCanvas(self.canvas_panel, highlightthickness=0, bg="#08121d", bd=0)
        self.hud_canvas.grid(row=0, column=0, sticky="nswe")
        self.animation_frame = 0

        # Left branding box with Friday logo and GitHub handle
        self.branding_frame = CTkFrame(self.canvas_panel, fg_color="#02121d", corner_radius=20, width=240, height=120)
        self.branding_frame.place(x=18, y=18)

        branding_logo = ctk.CTkCanvas(self.branding_frame, width=80, height=80, bg="#02121d", highlightthickness=0, bd=0)
        branding_logo.place(x=12, y=16)
        self._draw_happy_face_logo(branding_logo, 40, 40, 30)

        CTkLabel(self.branding_frame, text="FRIDAY", font=("Roboto", 18, "bold"), text_color="#00ffff").place(x=105, y=18)
        CTkLabel(self.branding_frame, text="GitHub: @kenjie2cool4school", font=("Roboto", 10), text_color="#5fb3ff").place(x=105, y=55)

        # Response panel - BIGGER
        self.response_panel = CTkFrame(self.chat_view, fg_color="#0a1b2b", corner_radius=20)
        self.response_panel.grid(row=1, column=0, sticky="nswe")
        self.response_panel.grid_columnconfigure(0, weight=1)
        self.response_panel.grid_rowconfigure(0, weight=1)
        self.response_panel.grid_rowconfigure(1, weight=0)

        # Chat container with larger response box
        chat_container = CTkFrame(self.response_panel, fg_color="transparent")
        chat_container.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        chat_container.grid_columnconfigure(0, weight=1)
        chat_container.grid_rowconfigure(0, weight=1)

        self.response_box = CTkTextbox(chat_container, height=250, fg_color="#07141f", text_color="#c7f7ff", corner_radius=16, wrap="word")
        self.response_box.grid(row=0, column=0, sticky="nsew")
        self.response_box.configure(state="disabled")

        # Input frame with file upload
        self.input_frame = CTkFrame(self.response_panel, fg_color="#04131f", corner_radius=16)
        self.input_frame.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="we")
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.input_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Ask FRIDAY anything...", fg_color="#0a1c29", text_color="#e4ffff", corner_radius=14)
        self.input_entry.grid(row=0, column=0, padx=14, pady=14, sticky="we")
        self.input_entry.bind("<Return>", self._on_enter_pressed)

        # Upload file button
        upload_btn = CTkButton(self.input_frame, text="📎 File", width=80, corner_radius=14, fg_color="#1a6d4d", hover_color="#0d9d6a", command=self._upload_file)
        upload_btn.grid(row=0, column=1, padx=4, pady=14)

        self.send_button = CTkButton(self.input_frame, text="Send", width=100, corner_radius=16, fg_color="#10d2ff", hover_color="#0de1ff", command=self._send_prompt)
        self.send_button.grid(row=0, column=2, padx=(4, 14), pady=14)

        # ========== CREDITS VIEW ==========
        self.credits_view = CTkFrame(self.main_frame, fg_color="#07101f", corner_radius=24)
        self.credits_view.grid_columnconfigure(0, weight=1)
        self.credits_view.grid_rowconfigure(0, weight=1)

        credits_container = CTkFrame(self.credits_view, fg_color="transparent")
        credits_container.pack(fill="both", expand=True, padx=20, pady=20)

        logo_row = CTkFrame(credits_container, fg_color="#07141f", corner_radius=16)
        logo_row.pack(fill="x", pady=(0, 18), padx=8)

        logo_canvas = ctk.CTkCanvas(logo_row, width=120, height=120, bg="#07141f", highlightthickness=0, bd=0)
        logo_canvas.pack(side="left", padx=12, pady=10)
        self._draw_friday_logo(logo_canvas, 60, 60, 45)

        logo_text = CTkFrame(logo_row, fg_color="transparent")
        logo_text.pack(side="left", fill="both", expand=True, padx=8, pady=10)
        CTkLabel(logo_text, text="F.R.I.D.A.Y", font=("Roboto", 20, "bold"), text_color="#00ffff").pack(anchor="w")
        CTkLabel(logo_text, text="@kenjie2cool4school", font=("Roboto", 12), text_color="#5fb3ff").pack(anchor="w", pady=(8, 0))

        self.credits_text = CTkTextbox(credits_container, fg_color="#07141f", text_color="#c7f7ff", corner_radius=16)
        self.credits_text.pack(fill="both", expand=True)
        
        # Get current system stats
        status = self.monitor.get_system_status()
        cpu_usage = status.get('cpu', '--')
        ram_usage = status.get('ram', '--')
        
        self.credits_text.insert("1.0", f"""F.R.I.D.A.Y | Futuristic AI Assistant
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👨‍💻 DEVELOPER:
   @kenjie2cool4school

🤖 AI MODELS:
   • OpenAI GPT-4 & GPT-3.5
   • Open Router AI Models
   • Advanced Language Processing

🛠️ TECHNOLOGIES:
   • CustomTkinter - Modern UI Framework
   • Python 3.x - Core Language
   • Text-to-Speech - Voice Synthesis
   • System Monitoring API

💻 SYSTEM STATUS:
   CPU: {cpu_usage}%
   RAM: {ram_usage}%

🎨 DESIGN:
   Cyberpunk Cinematic Interface
   Neon Strobing Effects
   Real-time HUD Animations

🔧 VERSION:
   1.0.0 - Operational

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 PROJECT PURPOSES:
   (Empty space reserved for future features
    and experimental implementations)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌐 FOLLOW ON GITHUB:
   GitHub: @kenjie2cool4school
   Repository: FridayAI
   
   Follow for updates and new features!

📧 CREDITS:
   Built by @kenjie2cool4school
   Powered by OpenAI & Open Router

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
© 2026 All Rights Reserved
""")
        self.credits_text.configure(state="disabled")

        # ========== SETTINGS VIEW ==========
        self.settings_view = CTkFrame(self.main_frame, fg_color="#07101f", corner_radius=24)
        self.settings_view.grid_columnconfigure(0, weight=1)
        self.settings_view.grid_rowconfigure(0, weight=1)

        settings_container = CTkFrame(self.settings_view, fg_color="transparent")
        settings_container.pack(fill="both", expand=True, padx=20, pady=20)

        settings_scroll_frame = CTkFrame(settings_container, fg_color="transparent")
        settings_scroll_frame.pack(fill="both", expand=True)

        # Neon Color Selection
        color_frame = CTkFrame(settings_scroll_frame, fg_color="#07101f", corner_radius=12)
        color_frame.pack(padx=0, pady=10, fill="x")
        
        CTkLabel(color_frame, text="🌈 Neon Color:", font=("Roboto", 14, "bold"), text_color="#00ffff").pack(anchor="w", padx=15, pady=(12, 5))
        
        color_buttons_frame = CTkFrame(color_frame, fg_color="transparent")
        color_buttons_frame.pack(padx=15, pady=(5, 12))
        
        colors = [
            ("Green", "#00FF00"),
            ("Cyan", "#00FFFF"),
            ("Magenta", "#FF00FF"),
            ("Gold", "#FFD700"),
            ("Pink", "#FF0080")
        ]
        
        for color_name, color_code in colors:
            btn = CTkButton(
                color_buttons_frame,
                text=color_name,
                width=80,
                fg_color=color_code,
                hover_color=color_code,
                text_color="#000000",
                command=lambda c=color_code: self._set_neon_color(c)
            )
            btn.pack(side="left", padx=5)

        # Strobe Speed Slider
        speed_frame = CTkFrame(settings_scroll_frame, fg_color="#07101f", corner_radius=12)
        speed_frame.pack(padx=0, pady=10, fill="x")
        
        CTkLabel(speed_frame, text="⚡ Strobe Speed:", font=("Roboto", 14, "bold"), text_color="#00ffff").pack(anchor="w", padx=15, pady=(12, 5))
        
        speed_slider_frame = CTkFrame(speed_frame, fg_color="transparent")
        speed_slider_frame.pack(padx=15, pady=(5, 12), fill="x")
        
        self.speed_slider = ctk.CTkSlider(
            speed_slider_frame,
            from_=50,
            to=500,
            number_of_steps=45,
            command=lambda v: self._update_strobe_speed(int(float(v))),
            fg_color="#1a4d6d"
        )
        self.speed_slider.set(self.strobe_speed)
        self.speed_slider.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.speed_label = CTkLabel(speed_slider_frame, text=f"{self.strobe_speed}ms", font=("Roboto", 12), text_color="#00ffff", width=60)
        self.speed_label.pack(side="left")

        # Strobe Toggle
        toggle_frame = CTkFrame(settings_scroll_frame, fg_color="#07101f", corner_radius=12)
        toggle_frame.pack(padx=0, pady=10, fill="x")
        
        CTkLabel(toggle_frame, text="💡 Strobing Effect:", font=("Roboto", 14, "bold"), text_color="#00ffff").pack(anchor="w", padx=15, pady=(12, 5))
        
        self.strobe_toggle = ctk.CTkSwitch(
            toggle_frame,
            text="Enable Neon Strobing",
            onvalue=True,
            offvalue=False,
            command=self._toggle_strobing,
            text_color="#00ffff"
        )
        self.strobe_toggle.pack(anchor="w", padx=15, pady=(5, 12))
        self.strobe_toggle.select() if self.strobing_enabled else self.strobe_toggle.deselect()

        # Reset button
        reset_btn = CTkButton(
            settings_scroll_frame,
            text="Reset to Defaults",
            command=self._reset_settings,
            fg_color="#6d4d1a",
            hover_color="#9d7a0d"
        )
        reset_btn.pack(pady=20)

        # Store views
        self.view_widgets["chat"] = self.chat_view
        self.view_widgets["credits"] = self.credits_view
        self.view_widgets["settings"] = self.settings_view

        # Show credits view by default
        self._show_view("credits")

    def _build_bottom_panel(self):
        self.bottom_frame = CTkFrame(self, height=70, fg_color="#07101f", corner_radius=12)
        self.bottom_frame.grid(row=2, column=0, columnspan=2, sticky="nswe", padx=20, pady=(0, 20))
        self.bottom_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Developer/Credits Button - Now switches view
        dev_button = CTkButton(
            self.bottom_frame, 
            text="📋 Developer / Credits", 
            command=lambda: self._show_view("credits"),
            fg_color="#1a4d6d",
            hover_color="#0d6a9d",
            text_color="#00ffff",
            corner_radius=16,
            font=("Roboto", 14, "bold"),
            height=50
        )
        dev_button.grid(row=0, column=0, padx=12, pady=10, sticky="we")

        # AI Chat Button - Switches to chat view
        ai_button = CTkButton(
            self.bottom_frame, 
            text="🤖 AI Chat", 
            command=lambda: self._show_view("chat"),
            fg_color="#1a6d4d",
            hover_color="#0d9d6a",
            text_color="#00ffff",
            corner_radius=16,
            font=("Roboto", 14, "bold"),
            height=50
        )
        ai_button.grid(row=0, column=1, padx=12, pady=10, sticky="we")

        # Settings Button - Switches to settings view
        settings_button = CTkButton(
            self.bottom_frame, 
            text="⚙️ Settings", 
            command=lambda: self._show_view("settings"),
            fg_color="#6d4d1a",
            hover_color="#9d7a0d",
            text_color="#00ffff",
            corner_radius=16,
            font=("Roboto", 14, "bold"),
            height=50
        )
        settings_button.grid(row=0, column=2, padx=12, pady=10, sticky="we")

    def _build_overlay(self):
        self.overlay = CTkFrame(self, fg_color="#02080f", corner_radius=0)
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        # Boot canvas for logo animation
        boot_canvas = ctk.CTkCanvas(self.overlay, width=260, height=220, bg="#02080f", highlightthickness=0, bd=0)
        boot_canvas.place(relx=0.5, rely=0.35, anchor="center")
        self._draw_friday_logo(boot_canvas, 130, 110, 58)
        
        self.boot_text = CTkLabel(self.overlay, text="F.R.I.D.A.Y | Booting sequence initialized...", font=("Roboto", 16, "bold"), text_color="#7df1ff")
        self.boot_text.place(relx=0.5, rely=0.65, anchor="center")
        
        dev_label = CTkLabel(self.overlay, text="Developer: @kenjie2cool4school", font=("Roboto", 11), text_color="#5FB3FF")
        dev_label.place(relx=0.5, rely=0.85, anchor="center")
        
        self.overlay.lift()

    def _dummy_action(self):
        self.append_ai_response("Navigation is ready. More HUD modules can be added.")

    def _show_view(self, view_name):
        """Switch between different views (chat, credits, settings)."""
        # Hide all views
        for view in self.view_widgets.values():
            view.grid_remove()
        
        # Show selected view
        self.view_widgets[view_name].grid()
        self.current_view = view_name
        
        if view_name == "chat":
            self.input_entry.focus_set()

    def _upload_file(self):
        """Open file dialog to upload files/images under 5MB."""
        file_types = [
            ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
            ("Text files", "*.txt *.md *.pdf"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Select a file to upload (max 5MB)",
            filetypes=file_types
        )
        
        if file_path:
            file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
            
            if file_size_mb > 5:
                self.append_ai_response(f"❌ File too large! {file_size_mb:.2f}MB (max 5MB allowed)")
                return
            
            file_name = os.path.basename(file_path)
            self.append_ai_response(f"📁 Uploaded: {file_name} ({file_size_mb:.2f}MB)", clear=False)
            self.set_ai_status("Processing File")
            
            # Here you can add logic to process the file with the AI
            # For now, just acknowledge it
            self.after(1000, lambda: self.set_ai_status("Ready"))

    def _set_neon_color(self, color_code):
        """Set the neon color."""
        self.neon_colors[0] = color_code
        self.append_ai_response(f"🌈 Neon color changed!")

    def _update_strobe_speed(self, speed):
        """Update the strobe speed."""
        self.strobe_speed = speed
        if hasattr(self, 'speed_label'):
            self.speed_label.configure(text=f"{speed}ms")

    def _toggle_strobing(self):
        """Toggle the strobing effect."""
        self.strobing_enabled = not self.strobing_enabled
        status = "✅ Strobing ON" if self.strobing_enabled else "❌ Strobing OFF"
        self.append_ai_response(status)

    def _reset_settings(self):
        """Reset settings to defaults."""
        self.neon_colors = ["#00FF00", "#00FFFF", "#FF00FF", "#FFD700", "#FF0080"]
        self.current_color_index = 0
        self.strobe_speed = 200
        self.strobing_enabled = True
        self.strobe_counter = 0
        if hasattr(self, 'speed_slider'):
            self.speed_slider.set(200)
        if hasattr(self, 'strobe_toggle'):
            self.strobe_toggle.select()
        self.append_ai_response("🔄 Settings reset to defaults.")


    def _on_enter_pressed(self, event=None):
        self._send_prompt()

    def _send_prompt(self):
        prompt = self.input_entry.get().strip()
        if not prompt:
            return
        self.input_entry.delete(0, "end")
        self.append_ai_response(f"You: {prompt}\n", clear=False)
        self.set_ai_status("Processing")

        command_result = self.command_processor.parse_command(prompt)
        if command_result:
            self.append_ai_response(command_result)
            if self.voice_agent:
                self.voice_agent.speak(command_result)
            self.set_ai_status("Ready")
            return

        self.ai_engine.async_query(prompt, self.append_ai_response)

    def append_ai_response(self, text: str, clear: bool = False):
        if clear:
            self.response_box.configure(state="normal")
            self.response_box.delete("1.0", "end")
            self.response_box.configure(state="disabled")
            return

        self.response_box.configure(state="normal")
        self.response_box.insert("end", "FRIDAY: ")
        self.response_box.see("end")
        self._typing_effect(text)
        self.response_box.configure(state="disabled")

    def _typing_effect(self, text: str):
        self.response_box.configure(state="normal")
        for char in text:
            self.response_box.insert("end", char)
            self.response_box.see("end")
            self.response_box.update_idletasks()
            time.sleep(0.007)
        self.response_box.insert("end", "\n\n")
        self.response_box.configure(state="disabled")

    def update_time(self):
        now = datetime.now()
        self.time_label.configure(text=now.strftime("%H:%M"))
        self.date_label.configure(text=now.strftime("%A, %B %d, %Y"))
        self.after(1000, self.update_time)

    def update_system_readouts(self):
        status = self.monitor.get_system_status()
        self.cpu_label.configure(text=f"CPU: {status.get('cpu')}%")
        self.ram_label.configure(text=f"RAM: {status.get('ram')}%")
        temp_text = f"Temp: {status.get('temp')}°C" if status.get('temp') is not None else "Temp: N/A"
        self.temp_label.configure(text=temp_text)
        self.internet_label.configure(text="Internet: Online")
        self.after(2000, self.update_system_readouts)

    def set_mic_status(self, active: bool):
        self.mic_label.configure(text=f"Mic: {'Active' if active else 'Offline'}")

    def set_ai_status(self, status: str):
        self.ai_label.configure(text=f"AI: {status}")
        self.status_chip.configure(text=status)

    def start_boot_sequence(self):
        def boot():
            self._play_boot_audio()
            messages = [
                "F.R.I.D.A.Y | Initializing neural matrix...",
                "F.R.I.D.A.Y | Syncing sensors and network...",
                "F.R.I.D.A.Y | Loading cinematic HUD layers...",
                "F.R.I.D.A.Y | Deploying visual effects engine...",
                "F.R.I.D.A.Y is online and ready."
            ]
            for message in messages:
                self.boot_text.configure(text=message)
                time.sleep(1.2)
            self.overlay.destroy()
            self.set_ai_status("Ready")
            self.append_ai_response("Welcome. F.R.I.D.A.Y Assistant is active and ready to assist.")

        thread = threading.Thread(target=boot, daemon=True)
        thread.start()

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.attributes("-fullscreen", self.fullscreen)
        self.fullscreen_button.configure(text="Window" if self.fullscreen else "Fullscreen")

    def _draw_animated_background(self, width, height):
        """Draw animated background with grid pattern and gradient effects."""
        # Grid lines
        grid_size = 40
        for x in range(0, width, grid_size):
            self.hud_canvas.create_line(x, 0, x, height, fill="#0a2a3a", width=1)
        for y in range(0, height, grid_size):
            self.hud_canvas.create_line(0, y, width, y, fill="#0a2a3a", width=1)
        
        # Animated flowing lines
        flow_offset = (self.animation_frame * 0.5) % width
        self.hud_canvas.create_line(flow_offset, 0, flow_offset - width, height, fill="#0d4a6a", width=1)
        self.hud_canvas.create_line(flow_offset + grid_size, 0, flow_offset + grid_size - width, height, fill="#0d4a6a", width=1)

    def _draw_rotating_ring(self, cx, cy, radius, angle):
        """Draw a rotating decorative ring."""
        segments = 12
        angle_step = 360 / segments
        for i in range(segments):
            a1 = math.radians(angle + i * angle_step)
            a2 = math.radians(angle + (i + 1) * angle_step)
            x1 = cx + radius * math.cos(a1)
            y1 = cy + radius * math.sin(a1)
            x2 = cx + radius * math.cos(a2)
            y2 = cy + radius * math.sin(a2)
            color = "#00FF99" if i % 2 == 0 else "#00D9FF"
            self.hud_canvas.create_line(x1, y1, x2, y2, fill=color, width=2)

    def _draw_central_happy_face(self, cx, cy, radius):
        """Draw a small animated happy face in the center."""
        # Get current neon color with FIXED strobing
        if self.strobing_enabled:
            color_index = (self.strobe_counter * 60) // self.strobe_speed % len(self.neon_colors)
            neon_color = self.neon_colors[color_index]
        else:
            neon_color = self.neon_colors[0]
        
        # Head
        self.hud_canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            fill=neon_color, outline=neon_color, width=2
        )
        
        # Eyes
        eye_offset = radius * 0.4
        eye_r = radius * 0.15
        self.hud_canvas.create_oval(
            cx - eye_offset - eye_r, cy - eye_r * 0.8 - eye_r,
            cx - eye_offset - eye_r + eye_r * 1.8, cy - eye_r * 0.8 + eye_r,
            fill="#001a33", outline="#1A66CC", width=1
        )
        self.hud_canvas.create_oval(
            cx + eye_offset - eye_r, cy - eye_r * 0.8 - eye_r,
            cx + eye_offset - eye_r + eye_r * 1.8, cy - eye_r * 0.8 + eye_r,
            fill="#001a33", outline="#1A66CC", width=1
        )
        
        # Eyes shine
        self.hud_canvas.create_oval(
            cx - eye_offset - 2, cy - eye_r * 0.8 - 2,
            cx - eye_offset + 4, cy - eye_r * 0.8 + 4,
            fill="#00FF99"
        )
        self.hud_canvas.create_oval(
            cx + eye_offset - 2, cy - eye_r * 0.8 - 2,
            cx + eye_offset + 4, cy - eye_r * 0.8 + 4,
            fill="#00FF99"
        )
        
        # Mouth
        mouth_y = cy + eye_r * 0.8
        self.hud_canvas.create_arc(
            cx - radius * 0.5, mouth_y - radius * 0.3,
            cx + radius * 0.5, mouth_y + radius * 0.3,
            start=0, extent=180,
            fill="", outline="#FFD700", width=2
        )

    def _start_animations(self):
        self.particles = VisualEffects.create_particles(self.hud_canvas, count=40)
        self._animate_hud()

    def _animate_hud(self):
        width = self.hud_canvas.winfo_width()
        height = self.hud_canvas.winfo_height()
        self.hud_canvas.delete("all")
        
        # Animated background grid pattern
        self._draw_animated_background(width, height)
        
        # Particle system
        for particle in self.particles:
            particle.update(width, height)

        # Dynamic scanning effect
        self.animation_frame = (self.animation_frame + 1) % 360
        
        # Animated core circle with multiple rings
        core_x = width * 0.5
        core_y = height * 0.4
        
        # Neon strobing effect - FIXED
        if self.strobing_enabled:
            # Properly cycle through colors based on strobe speed
            self.strobe_counter += 1
            color_index = (self.strobe_counter * 60) // self.strobe_speed % len(self.neon_colors)
            neon_color = self.neon_colors[color_index]
            self.neon_glow_intensity = abs(math.sin(self.animation_frame * 0.05))
        else:
            neon_color = self.neon_colors[0]
            self.neon_glow_intensity = 0.5
        
        # Outer pulsing ring with neon glow
        pulse = 20 + 8 * math.sin(self.animation_frame * 0.05)
        for i in range(3, 0, -1):
            glow_width = max(1, int(4 * (1 - i/3) * self.neon_glow_intensity))
            self.hud_canvas.create_oval(
                core_x - 120 - pulse - (i * 2),
                core_y - 120 - pulse - (i * 2),
                core_x + 120 + pulse + (i * 2),
                core_y + 120 + pulse + (i * 2),
                outline=neon_color,
                width=glow_width,
                tags="core"
            )
        
        # Primary glowing ring with neon color
        self.hud_canvas.create_oval(
            core_x - 100,
            core_y - 100,
            core_x + 100,
            core_y + 100,
            outline=neon_color,
            width=4,
            tags="core"
        )
        
        # Middle ring with rotation effect
        angle = (self.animation_frame * 2) % 360
        self._draw_rotating_ring(core_x, core_y, 75, angle)
        
        # Inner core ring
        self.hud_canvas.create_oval(
            core_x - 50,
            core_y - 50,
            core_x + 50,
            core_y + 50,
            outline=neon_color,
            width=3,
            tags="core"
        )
        
        # Central happy face
        self._draw_central_happy_face(core_x, core_y, 35)
        
        # Dynamic scanning line with neon color
        scan_offset = (self.animation_frame / 360) * height
        self.hud_canvas.create_line(
            20, core_y + scan_offset - 5, 
            width - 20, core_y + scan_offset - 5,
            fill=neon_color,
            width=3,
            tags="core"
        )
        
        # Animated waveform visualization (smaller, centered under the core)
        VisualEffects.animate_waveform(self.hud_canvas, bars=12, width=width, height=height)
        
        # Status text with neon color
        self.hud_canvas.create_text(
            core_x, core_y + 90,
            text="F.R.I.D.A.Y | Operational",
            fill=neon_color,
            font=("Roboto", 16, "bold"),
            tags="core"
        )
        
        self.after(60, self._animate_hud)
