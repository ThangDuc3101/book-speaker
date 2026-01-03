import json
import os
from typing import Dict, Any

STATE_FILE = "state.json"

class StateManager:
    """
    Persists playback state to a JSON file.
    """
    def __init__(self, filename: str = STATE_FILE):
        self.filename = filename

    def load_state(self) -> Dict[str, Any]:
        """
        Loads state from JSON. Returns default if not found.
        """
        if not os.path.exists(self.filename):
            return self.get_default_state()
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return self.get_default_state()

    def save_state(self, state: Dict[str, Any]):
        """
        Saves state dict to JSON atomically (write temp then rename).
        F2 Fix: Atomic write to prevent corruption.
        """
        temp_filename = self.filename + ".tmp"
        try:
            with open(temp_filename, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=4)
            
            # Atomic rename (replace)
            os.replace(temp_filename, self.filename)
        except IOError as e:
            print(f"Error saving state: {e}")
            if os.path.exists(temp_filename):
                os.remove(temp_filename)

    def update_progress(self, book_path: str, chapter_idx: int, sentence_idx: int):
        """
        Helper to update progress for a specific book.
        Structure: {"books": { "path/to/book": {"chapter": 1, "sentence": 5} }}
        """
        # Normalize path
        book_path = os.path.abspath(book_path)
        
        state = self.load_state()
        if "books" not in state:
            state["books"] = {}
        
        state["books"][book_path] = {
            "chapter_idx": chapter_idx,
            "sentence_idx": sentence_idx
        }
        state["last_book"] = book_path
        
        self.save_state(state)

    def get_progress(self, book_path: str) -> Dict[str, int]:
        book_path = os.path.abspath(book_path)
        state = self.load_state()
        books = state.get("books", {})
        return books.get(book_path, {"chapter_idx": 0, "sentence_idx": 0})

    def get_default_state(self):
        return {
            "version": 1,
            "last_book": None,
            "books": {}
        }
