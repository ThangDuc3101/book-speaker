from pydub import AudioSegment
import os

class AudioMixer:
    """
    Handles mixing of TTS voice with background music using pydub (requires ffmpeg).
    """
    
    def overlay_background(self, voice_file: str, bg_file: str, output_file: str, ducking_db: int = -20):
        """
        Overlays background music onto voice file with ducking (volume reduction).
        """
        try:
            # Load Audio
            voice = AudioSegment.from_file(voice_file)
            bg = AudioSegment.from_file(bg_file)

            # Ducking: Reduce Volume of BG
            bg_ducked = bg + ducking_db

            # Loop BG to cover Voice length
            if len(bg_ducked) < len(voice):
                # Calculate required loops
                loops = (len(voice) // len(bg_ducked)) + 1
                bg_combined = bg_ducked * loops
            else:
                bg_combined = bg_ducked

            # Trim BG to exact Voice length
            bg_final = bg_combined[:len(voice)]

            # Overlay: Voice on top of BG
            # position=0 means start at beginning
            mixed = bg_final.overlay(voice, position=0)

            # Export
            mixed.export(output_file, format="mp3")
            return True
            
        except Exception as e:
            print(f"Mixing Error: {e}")
            return False
