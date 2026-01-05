from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Static, Log, Input, Button, Label, Select
from textual import work
from textual.binding import Binding

import asyncio
import os
import threading

from src.app.player import BookPlayer
from src.adapters.tts_engine import TTSEngine
from src.core.state_manager import StateManager

class BookSpeakerApp(App):
    CSS = """
    Screen {
        layout: vertical;
    }
    #action_button {
        height: 3;
        width: 100%;
        background: $primary;
        color: $text;
        text-style: bold;
        border: none;
        margin-top: 1;
        margin-bottom: 1;
    }
    #action_button.playing {
        background: $warning;
        color: $surface;
    }
    #action_button.paused {
        background: $success;
        color: $surface;
    }
    #action_button.ready {
        background: $success;
        color: $surface;
    }
    #text_display {
        height: 1fr;
        border: solid green;
        padding: 1;
        text-align: center;
        content-align: center middle;
        text-style: bold;
        background: $surface;
    }
    #log_panel {
        height: 10;
        border: solid gray;
        dock: bottom;
    }
    #input_container {
        height: 3;
        dock: top;
        display: none; 
    }
    #voice_select {
        dock: top;
        margin-bottom: 1;
    }
    #nav_container {
        height: 3;
        margin-top: 1;
    }
    .nav_btn {
        width: 1fr;
        margin: 0 1; 
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("space", "toggle_play", "Play/Pause"),
        Binding("l", "pick_file", "Load Book"),
        Binding("m", "toggle_music", "Toggle Music"),
    ]

    def __init__(self):
        super().__init__()
        # Default to Female Northern Voice
        self.tts = TTSEngine(voice="vi-VN-HoaiMyNeural")
        self.state_manager = StateManager()
        self.player = BookPlayer(self.tts, self.state_manager)
        
        # Wire callbacks
        self.player.on_log = self.on_player_log
        self.player.on_progress = self.on_player_progress
        
        self.player_worker = None
        self.app_state = "LOAD" # LOAD, READY, PLAYING, PAUSED

    def compose(self) -> ComposeResult:
        yield Header()
        
        # Hidden input for path storage/display if needed
        with Horizontal(id="input_container"):
            yield Input(placeholder="Path to PDF file...", id="input_path")
        
        yield Select(
            [
                ("Hoài My (Nữ - Bắc)", "vi-VN-HoaiMyNeural"),
                ("Nam Minh (Nam - Bắc)", "vi-VN-NamMinhNeural"),
            ],
            value="vi-VN-HoaiMyNeural",
            id="voice_select",
            allow_blank=False
        )
        
        # Music Toggle Button
        yield Button("🎵 Music: OFF", id="btn_music_toggle", variant="default")

        # The Smart Action Button
        yield Button("LOAD BOOK", id="action_button", variant="primary")
        
        # Navigation
        with Horizontal(id="nav_container"):
            yield Button("<< Prev Page", id="btn_prev", classes="nav_btn")
            yield Button("Next Page >>", id="btn_next", classes="nav_btn")

        yield Static("Waiting for book...", id="text_display")
        yield Log(id="log_panel")
        yield Footer()

    def on_mount(self):
        self.log_msg("Welcome! Click 'LOAD BOOK' to start.")
        self.update_button_state("LOAD")

    def log_msg(self, msg: str):
        log = self.query_one(Log)
        log.write_line(msg)

    # --- Callbacks ---
    def on_player_log(self, msg: str):
        if threading.get_ident() == self._thread_id:
            self.log_msg(msg)
        else:
            self.call_from_thread(self.log_msg, msg)

    def on_player_progress(self, msg: str):
        if threading.get_ident() == self._thread_id:
            self.update_text_display(msg)
        else:
            self.call_from_thread(self.update_text_display, msg)

    def update_text_display(self, text: str):
        self.query_one("#text_display").update(text)

    # --- Actions ---
    
    def on_select_changed(self, event: Select.Changed):
        new_voice = str(event.value)
        self.player.tts.voice = new_voice
        self.log_msg(f"Voice changed to: {new_voice}")

    async def on_button_pressed(self, event: Button.Pressed):
        btn_id = event.button.id
        if btn_id == "action_button":
            if self.app_state == "LOAD":
                self.action_pick_file()
            elif self.app_state == "READY":
                self.action_toggle_play()
            elif self.app_state == "PLAYING":
                self.action_toggle_play()
            elif self.app_state == "PAUSED":
                self.action_toggle_play()
            elif self.app_state == "ERROR":
                self.action_pick_file()
        elif btn_id == "btn_prev":
            await self.change_page(-1)
        elif btn_id == "btn_next":
            await self.change_page(1)
        elif btn_id == "btn_music_toggle":
            self.action_toggle_music()

    async def change_page(self, offset: int):
        if not self.player.current_book_path:
             self.log_msg("No book loaded.")
             return

        # 1. Get current position from State Manager (most accurate)
        progress = self.state_manager.get_progress(self.player.current_book_path)
        current_page = progress.get("chapter_idx", 0)
        
        # 2. Calculate new page
        new_page = max(0, current_page + offset)
        
        self.log_msg(f"Skipping to Page {new_page}...")
        
        # 3. Stop player logic
        if self.player.is_playing:
            self.player.stop()
            # Wait a bit for threads to die? 
            # Ideally we should await self.player_worker but it might be detached.
            # Simple hack: Just update state and restart.
            await asyncio.sleep(0.5) 

        # 4. Set NEW start position
        self.player.start_chapter = new_page
        self.player.start_sentence = 0 # Start of page
        
        # 5. Update state manager so persistent storage matches
        self.state_manager.update_progress(self.player.current_book_path, new_page, 0)
        
        # 6. Restart
        self.log_msg("Buffering...")
        self.start_player_worker()
        self.update_button_state("PLAYING")

    @work(thread=True)
    def action_pick_file(self):
        import tkinter.filedialog
        import tkinter
        
        # Create hidden root window
        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True) # Make dialog appear on top
        
        file_path = tkinter.filedialog.askopenfilename(
            title="Select PDF Book",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")]
        )
        
        root.destroy()
        
        if file_path:
             self.call_from_thread(self.handle_file_picked, file_path)

    async def handle_file_picked(self, path: str):
        path = path.strip()
        if os.path.exists(path):
            self.log_msg(f"Loading: {path}")
            self.query_one("#input_path").value = path # Store it
            
            await self.player.load_book(path)
            
            filename = os.path.basename(path)
            self.log_msg(f"Loaded: {filename}")
            
            self.update_button_state("READY")
        else:
            self.log_msg(f"Error: Invalid file: {path}")
            self.update_button_state("ERROR")

    def action_toggle_play(self):
        if self.app_state == "READY" or self.app_state == "PAUSED":
            self.log_msg("Starting Playback...")
            self.start_player_worker()
            self.update_button_state("PLAYING")
        elif self.app_state == "PLAYING":
            self.log_msg("Pausing...")
            self.player.stop()
            self.update_button_state("PAUSED")

    def update_button_state(self, state: str):
        self.app_state = state
        btn = self.query_one("#action_button")
        
        # Remove old classes
        btn.remove_class("playing", "paused", "ready")
        
        if state == "LOAD":
            btn.label = "LOAD BOOK"
            btn.variant = "primary"
        elif state == "READY":
            btn.label = "START READING"
            btn.add_class("ready")
        elif state == "PLAYING":
            btn.label = "PAUSE (Reading...)"
            btn.add_class("playing")
        elif state == "PAUSED":
            btn.label = "RESUME"
            btn.add_class("paused")
        elif state == "ERROR":
            btn.label = "ERROR (Try Again)"
            btn.variant = "error"

    @work(exclusive=True)
    async def start_player_worker(self):
        await self.player.run()
        # If it finishes naturally
        if self.app_state == "PLAYING":
             self.update_button_state("PAUSED") # Or finish state

    # Command Palette Integration
    def get_commands(self, query: str):
        from textual.command import Hit
        
        yield Hit(
            score=1,
            match_text="Load Book",
            text="Load Book (Select File)",
            command=self.action_pick_file,
            help="Open file dialog"
        )
        yield Hit(
            score=1,
            match_text="Play Pause",
            text="Toggle Play/Pause",
            command=self.action_toggle_play,
            help="Start/Stop"
        )
        
        # Music
        yield Hit(
            score=1,
            match_text="Music Toggle Background",
            text="Toggle Background Music",
            command=self.action_toggle_music,
            help="Enable/Disable background music from 'music/' folder"
        )

        # Voices
        voices = [("Hoài My", "vi-VN-HoaiMyNeural"), ("Nam Minh", "vi-VN-NamMinhNeural")]
        for name, vid in voices:
            yield Hit(score=1, match_text=f"Voice {name}", text=f"Voice: {name}", command=lambda v=vid: self.set_voice(v), help=f"Set voice {name}")

    def action_toggle_music(self):
        # 1. Check if already playing
        if self.player.bg_music_path:
            self.player.bg_music_path = None
            self.log_msg("Background Music: OFF")
            try:
                self.query_one("#btn_music_toggle").label = "🎵 Music: OFF"
            except: pass
            return

        # 2. Check music folder
        music_dir = "music"
        if not os.path.exists(music_dir):
            os.makedirs(music_dir)
            
        files = [f for f in os.listdir(music_dir) if f.lower().endswith(".mp3")]
        
        if not files:
            self.log_msg("No .mp3 files found in 'music/' folder!")
            return
            
        # 3. Pick first one (or random could be improved)
        import random
        selected = random.choice(files)
        full_path = os.path.abspath(os.path.join(music_dir, selected))
        
        self.player.bg_music_path = full_path
        self.log_msg(f"Background Music: ON ({selected})")
        try:
            self.query_one("#btn_music_toggle").label = "🎵 Music: ON"
        except: pass

    def set_voice(self, voice_id):
        self.player.tts.voice = voice_id
        try: self.query_one("#voice_select").value = voice_id
        except: pass
        self.log_msg(f"Voice: {voice_id}")
