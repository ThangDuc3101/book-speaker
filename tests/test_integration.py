import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from src.app.player import BookPlayer
from src.adapters.tts_engine import TTSEngine
from src.core.state_manager import StateManager
from src.adapters.pdf_reader import PDFReader

# F10 Fix: Integration Test

class MockReader:
    def yield_chunks(self, start_page=0):
        # Yield 2 pages
        yield 0, "Hello World. This is a test."
        yield 1, "Page two here. Goodbye."

@pytest.fixture
def mock_tts():
    tts = TTSEngine()
    tts.generate_audio = AsyncMock(return_value=True)
    return tts

@pytest.fixture
def mock_state():
    state = StateManager("test_state.json")
    state.get_progress = MagicMock(return_value={"chapter_idx": 0, "sentence_idx": 0})
    return state

@pytest.mark.asyncio
async def test_pipeline_flow(mock_tts, mock_state):
    player = BookPlayer(mock_tts, mock_state)
    player.reader = MockReader()
    player.start_chapter = 0
    player.start_sentence = 0
    
    # Mock consumer to avoid ffplay
    player.consumer_playback = AsyncMock()
    
    # Run producer and transformer only
    producer_task = asyncio.create_task(player.producer_text_extraction())
    transformer_task = asyncio.create_task(player.transformer_tts())
    
    await producer_task
    await transformer_task
    
    # Verify processing
    assert player.text_queue.empty()
    # Audio queue should have items (4 sentences) + None
    # "Hello World." "This is a test." "Page two here." "Goodbye." + None
    
    count = 0
    while not player.audio_queue.empty():
        item = await player.audio_queue.get()
        if item is None: break
        count += 1
        
    assert count >= 4  # At least 4 valid items generated
