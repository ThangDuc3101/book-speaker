import pytest
import os
import json
from src.core.state_manager import StateManager

TEST_STATE_FILE = "test_state.json"

@pytest.fixture
def state_manager():
    if os.path.exists(TEST_STATE_FILE):
        os.remove(TEST_STATE_FILE)
    yield StateManager(filename=TEST_STATE_FILE)
    if os.path.exists(TEST_STATE_FILE):
        os.remove(TEST_STATE_FILE)

def test_default_state(state_manager):
    state = state_manager.load_state()
    assert state["version"] == 1
    assert state["books"] == {}

def test_save_and_load(state_manager):
    state_manager.update_progress("book1.pdf", 1, 5)
    
    # Reload
    new_manager = StateManager(filename=TEST_STATE_FILE)
    progress = new_manager.get_progress("book1.pdf")
    
    assert progress["chapter_idx"] == 1
    assert progress["sentence_idx"] == 5
    
    full_state = new_manager.load_state()
    assert full_state["last_book"] == "book1.pdf"
