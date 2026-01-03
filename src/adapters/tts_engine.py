import edge_tts
import os

class TTSEngine:
    """
    Adapter for Microsoft Edge TTS (Async).
    """
    def __init__(self, voice: str = None, rate: str = "+0%", pitch: str = "+0Hz"):
        # F6 Fix: Configurable Voice
        self.voice = voice if voice else "vi-VN-NamMinhNeural"
        self.rate = rate
        self.pitch = pitch

    async def generate_audio(self, text: str, output_path: str) -> bool:
        """
        Generates audio for the given text and saves to output_path.
        Returns True if successful.
        """
        if not text.strip():
            return False

        try:
            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate, pitch=self.pitch)
            await communicate.save(output_path)
            return True
        except Exception as e:
            print(f"TTS Error: {e}")
            return False
