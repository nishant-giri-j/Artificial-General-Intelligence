"""
Desktop Avatar Interface
Provides a visual presence for the AGI using a transparent overlay.
"""

import tkinter as tk
import threading
import time
import queue
from typing import Optional

class Avatar:
    """
    Manages the desktop avatar overlay.
    Runs in a separate thread to avoid blocking the main agent loop.
    """
    
    def __init__(self):
        self.root = None
        self.queue = queue.Queue() # From Main -> GUI
        self.input_queue = queue.Queue() # From GUI -> Main
        self.running = False
        self.thread = None
        
        # States: IDLE, THINKING, ACTION, SPEAKING, HAPPY, SAD, SURPRISED
        self.state = "IDLE"
        self.image_cache = {}
        
        # Frames map states to image keys
        self.frames = {
            "IDLE": ["avatar_idle"],
            "THINKING": ["avatar_thinking"],
            "ACTION": ["avatar_action"],
            "SPEAKING": ["avatar_speaking", "avatar_idle"],
            "LISTENING": ["avatar_speaking"],
            "HAPPY": ["avatar_happy"],
            "SAD": ["avatar_sad"],
            "SURPRISED": ["avatar_surprised"],
            "CONFUSED": ["avatar_confused"]
        }
        self.current_frame_idx = 0
        
        # Modern Styles
        self.bg_color = "#1e1e2e" # Dark Blue-Grey (Catppuccin vibes)
        self.input_bg = "#313244"
        self.text_color = "#cdd6f4"
        self.accent_color = "#89b4fa" # Blue
        self.user_bubble_color = "#89b4fa"
        self.agent_bubble_color = "#313244"
        
        print("✓ Avatar interface initialized")

    def _load_images(self):
        """Load images into TK cache (Must run in GUI thread)"""
        try:
            from PIL import Image, ImageTk
            import os
            
            assets_dir = "interface/assets"
            image_files = {
                "avatar_idle": "avatar_idle.png",
                "avatar_thinking": "avatar_thinking.png",
                "avatar_speaking": "avatar_speaking.png",
                "avatar_action": "avatar_action.png",
                "avatar_happy": "avatar_happy.png",
                "avatar_sad": "avatar_sad.png",
                "avatar_surprised": "avatar_surprised.png",
                "avatar_confused": "avatar_confused.png"
            }
            
            for key, filename in image_files.items():
                path = os.path.join(assets_dir, filename)
                if os.path.exists(path):
                    # Resize to fit window comfortably (smaller for modern UI)
                    img = Image.open(path)
                    img = img.resize((150, 150), Image.Resampling.LANCZOS)
                    self.image_cache[key] = ImageTk.PhotoImage(img)
                else:
                    if "avatar_idle" in self.image_cache:
                         self.image_cache[key] = self.image_cache["avatar_idle"]
                    print(f"⚠️ Missing asset: {path}")
                    
        except Exception as e:
            print(f"❌ Failed to load avatar images: {e}")

    def start(self):
        if self.running: return
        self.running = True
        self.thread = threading.Thread(target=self._run_gui, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.queue: self.queue.put(("STOP", None))

    def set_state(self, state: str):
        if self.queue: self.queue.put(("STATE", state))

    def say(self, message: str):
        if self.queue: self.queue.put(("SAY", message))

    def get_input(self) -> Optional[str]:
        try:
            return self.input_queue.get_nowait()
        except queue.Empty:
            return None

    def _run_gui(self):
        try:
            self.root = tk.Tk()
            self._load_images()
            
            self.root.overrideredirect(True)
            self.root.wm_attributes("-topmost", True)
            self.root.config(bg=self.bg_color)
            self.root.wm_attributes("-transparentcolor", "#000001") # Chroma Key if needed, but we use solid bg

            # Set Window Icon
            if "avatar_idle" in self.image_cache:
                self.root.iconphoto(True, self.image_cache["avatar_idle"])
            
            # Dimensions
            self.screen_width = self.root.winfo_screenwidth()
            self.screen_height = self.root.winfo_screenheight()
            self.window_width = 400
            self.window_height = 650
            self.x = self.screen_width - self.window_width - 40
            self.y = self.screen_height - self.window_height - 80
            self.root.geometry(f"{self.window_width}x{self.window_height}+{int(self.x)}+{int(self.y)}")
            
            self._make_draggable(self.root)
            
            # --- STRUCTURE ---
            
            # 1. Header (Avatar + Status)
            self.header_frame = tk.Frame(self.root, bg=self.bg_color, height=180)
            self.header_frame.pack(fill='x', padx=10, pady=(10, 0))
            self.header_frame.pack_propagate(False)
            
            # Avatar Image
            initial_img = self.image_cache.get("avatar_idle")
            self.label = tk.Label(self.header_frame, image=initial_img, bg=self.bg_color, bd=0)
            self.label.pack(side=tk.TOP, pady=5)
            self._make_draggable(self.label)
            
            # Name/Status
            self.status_label = tk.Label(self.header_frame, text="Misha • Online", font=("Segoe UI", 10), fg=self.text_color, bg=self.bg_color)
            self.status_label.pack(side=tk.TOP)

            # 2. Chat Area (Canvas with Scrollbar)
            self.chat_frame = tk.Frame(self.root, bg=self.bg_color)
            self.chat_frame.pack(fill='both', expand=True, padx=10, pady=5)
            
            self.chat_canvas = tk.Canvas(self.chat_frame, bg=self.bg_color, highlightthickness=0)
            self.scrollbar = tk.Scrollbar(self.chat_frame, orient="vertical", command=self.chat_canvas.yview)
            self.chat_content = tk.Frame(self.chat_canvas, bg=self.bg_color)
            
            self.chat_content.bind(
                "<Configure>",
                lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
            )
            
            self.window_id = self.chat_canvas.create_window((0, 0), window=self.chat_content, anchor="nw", width=self.window_width-40)
            self.chat_canvas.configure(yscrollcommand=self.scrollbar.set)
            
            self.chat_canvas.pack(side="left", fill="both", expand=True)
            self.scrollbar.pack(side="right", fill="y")
            
            # Bind scroll
            self.chat_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

            # 3. Input Area
            self.input_container = tk.Frame(self.root, bg=self.bg_color)
            self.input_container.pack(fill='x', side='bottom', padx=15, pady=15)
            
            self.entry = tk.Entry(
                self.input_container,
                font=("Segoe UI", 11),
                bg=self.input_bg,
                fg="white",
                insertbackground="white",
                relief="flat",
                bd=10 
            )
            self.entry.pack(fill='x', expand=True)
            self.entry.bind("<Return>", self._on_enter)
            self.entry.focus_set()
            
            # Initial Message
            self._add_message("Chat with me! I'm ready.", "agent")
            
            # Loops
            self.dragging = False 
            self.resizing = False
            self._animate()
            self._check_queue()
            
            self.root.mainloop()
            
        except Exception as e:
            print(f"❌ UI Error: {e}")

    def _add_message(self, text, sender):
        """Adds a bubble message to the chat"""
        if not self.running: return
        
        is_user = sender == "user"
        bg_color = self.user_bubble_color if is_user else self.agent_bubble_color
        fg_color = "#1e1e2e" if is_user else "#cdd6f4" # Dark text on blue, light on grey
        align = "e" if is_user else "w"
        
        # Container for the row
        row = tk.Frame(self.chat_content, bg=self.bg_color)
        row.pack(fill='x', pady=5)
        
        # Bubble Frame
        bubble = tk.Label(
            row, 
            text=text, 
            font=("Segoe UI", 10), 
            bg=bg_color, 
            fg=fg_color,
            wraplength=280,
            justify="left",
            padx=15, 
            pady=10,
            bd=0
        )
        
        # Pack with side based on sender
        bubble.pack(side="right" if is_user else "left", padx=5)
        
        # Curve edges with internal padding trick or just flat rects for now (Tkinter limitation)
        # We simulate rounded corners by not using sharp borders
        
        # Auto-scroll
        self.root.after(10, lambda: self.chat_canvas.yview_moveto(1.0))

    def _on_enter(self, event):
        text = self.entry.get().strip()
        if text:
            self._add_message(text, "user")
            self.input_queue.put(text)
            self.entry.delete(0, 'end')
            self.set_state("THINKING")

    def _animate(self):
        if not self.running: return
        frames = self.frames.get(self.state, self.frames["IDLE"])
        self.current_frame_idx = (self.current_frame_idx + 1) % len(frames)
        image_key = frames[self.current_frame_idx]
        
        if self.label and image_key in self.image_cache:
            img = self.image_cache[image_key]
            self.label.configure(image=img)
            self.label.image = img
            
        delay = 500 if self.state == "IDLE" else 200
        if self.root: self.root.after(delay, self._animate)

    def _check_queue(self):
        try:
            for _ in range(5):
                msg_type, content = self.queue.get_nowait()
                if msg_type == "STOP":
                    self.root.destroy()
                    return
                elif msg_type == "STATE":
                    if content in self.frames:
                        self.state = content
                        self.current_frame_idx = 0
                elif msg_type == "SAY":
                    self._add_message(content, "agent")
        except queue.Empty: pass
        if self.root: self.root.after(100, self._check_queue)

    def _on_mousewheel(self, event):
        self.chat_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    # --- DRAG HELPERS ---
    def _make_draggable(self, widget):
        widget.bind("<Button-1>", self._start_move)
        widget.bind("<ButtonRelease-1>", self._stop_move)
        widget.bind("<B1-Motion>", self._do_move)

    def _start_move(self, event):
        self.dragging = True
        self.drag_x = event.x
        self.drag_y = event.y

    def _stop_move(self, event):
        self.dragging = False
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")) # Re-calc on stop

    def _do_move(self, event):
        x = self.root.winfo_x() + (event.x - self.drag_x)
        y = self.root.winfo_y() + (event.y - self.drag_y)
        self.root.geometry(f"+{x}+{y}")
