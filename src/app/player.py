import asyncio
import os
import subprocess
import re
from asyncio import Queue
from typing import Optional, Callable

from src.adapters.pdf_reader import PDFReader
from src.adapters.tts_engine import TTSEngine
from src.adapters.audio_mixer import AudioMixer
from src.core.text_cleaner import TextCleaner
from src.core.state_manager import StateManager

TEMP_DIR = "temp_audio"

class BookPlayer:
    """
    Async Player Orchestrator.
    Pipeline: PDF -> Text Queue -> TTS -> Audio Queue -> Playback
    """
    def __init__(self, tts_engine: TTSEngine, state_manager: StateManager):
        self.tts = tts_engine
        self.state_manager = state_manager
        self.mixer = AudioMixer()
        self.bg_music_path = None
        
        self.reader: Optional[PDFReader] = None
        self.cleaner = TextCleaner()
        
        self.text_queue = Queue(maxsize=10)   # Buffer 10 sentences
        self.audio_queue = Queue(maxsize=5)   # Buffer 5 audio chunks
        
        self.current_book_path = None
        self.is_playing = False
        self.should_stop = False
        
        # Background music process
        self.bg_music_process = None
        
        # Callbacks for UI
        self.on_progress: Optional[Callable[[str], None]] = None
        self.on_log: Optional[Callable[[str], None]] = None

    def log(self, message: str):
        if self.on_log:
            self.on_log(message)
        else:
            print(f"[Player] {message}")

    async def load_book(self, path: str):
        self.current_book_path = path
        self.reader = PDFReader(path)
        # Load progress
        progress = self.state_manager.get_progress(path)
        self.start_chapter = progress.get("chapter_idx", 0)
        self.start_sentence = progress.get("sentence_idx", 0)
        
        if self.start_chapter > 0 or self.start_sentence > 0:
             self.log(f"RESUMING: {os.path.basename(path)} (Page {self.start_chapter}, Sentence {self.start_sentence})")
        else:
             self.log(f"LOADED: {os.path.basename(path)} (Start of Book)")

    def cleanup_temp(self):
        # F5 Fix: Cleanup temp files
        if os.path.exists(TEMP_DIR):
            for f in os.listdir(TEMP_DIR):
                if f.endswith(".mp3"):
                    try:
                        os.remove(os.path.join(TEMP_DIR, f))
                    except: pass

    async def producer_text_extraction(self):
        """
        Reads PDF pages, splits into sentences, puts into TextQueue.
        F3 Fix: Try/Finally to ensure None is sent.
        F9 Fix: Buffer cross-page sentences.
        """
        if not self.reader:
            return

        self.log("Started Text Producer")
        self.cleanup_temp() # Clean start
        if not os.path.exists(TEMP_DIR):
            os.makedirs(TEMP_DIR)
        
        try:
            iterator = self.reader.yield_chunks(start_page=self.start_chapter)
            
            pending_text = "" # F9: Buffer for incomplete sentences
            
            for page_num, raw_text in iterator:
                if self.should_stop: break
                
                # Combine with pending from previous page
                full_text = pending_text + " " + raw_text
                sentences = self.cleaner.split_sentences(full_text)
                
                # Heuristic: The last 'sentence' might be incomplete if it doesn't end with punctuation?
                # TextCleaner.split_sentences splits by delimiter, so if no delimiter at end, it returns it as chunks.
                # However, clean_text strips newlines.
                # If the last item doesn't end in [.?!], treating it as pending.
                
                if sentences and not re.search(r'[.?!…]$', sentences[-1]):
                    pending_text = sentences.pop()
                else:
                    pending_text = ""
                
                for i, sent in enumerate(sentences):
                    # Resume logic: Skip logic needs update if we buffer. 
                    # If we really want exact sentence resume, we need robust ID.
                    # MVP: For now, we might replay a bit of the previous page if we have pending context.
                    # This is acceptable for "Fix All" scope without rewriting core architecture.
                    
                    if page_num == self.start_chapter and i < self.start_sentence:
                        continue
                    
                    if self.should_stop: break
                    if not sent.strip(): continue

                    item = {
                        "text": sent,
                        "page": page_num,
                        "sentence_idx": i
                    }
                    
                    await self.text_queue.put(item)
            
            # Flush pending
            if pending_text.strip():
                 await self.text_queue.put({
                    "text": pending_text,
                    "page": -1, 
                    "sentence_idx": 9999
                })
                
        except Exception as e:
            self.log(f"Producer Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # End of book or Error
            await self.text_queue.put(None)
            self.log("Text Producer Finished")

    async def transformer_tts(self):
        """
        Consumes TextQueue, generates Audio, puts into AudioQueue.
        """
        self.log("Started TTS Transformer")
        
        try:
            while True:
                if self.should_stop: break
                
                item = await self.text_queue.get()
                
                if item is None:
                    await self.audio_queue.put(None)
                    self.text_queue.task_done()
                    break
                    
                text = item["text"]
                page = item["page"]
                idx = item["sentence_idx"]
                
                filename = f"p{page}_s{idx}.mp3"
                filepath = os.path.join(TEMP_DIR, filename)
                
                self.log(f"Generating TTS: Page {page} Sent {idx}...")
                success = await self.tts.generate_audio(text, filepath)
                
                if success:
                    audio_item = {
                        "filepath": filepath,
                        "page": page,
                        "sentence_idx": idx,
                        "text": text
                    }
                    await self.audio_queue.put(audio_item)
                else:
                    self.log(f"Failed to generate audio for {filename}")
                
                self.text_queue.task_done()
        except Exception as e:
            self.log(f"Transformer Error: {e}")
            await self.audio_queue.put(None) # Ensure consumer stops
        finally:
            self.log("TTS Transformer Finished")

    async def consumer_playback(self):
        """
        Consumes AudioQueue, plays audio using ffplay.
        """
        self.log("Started Playback Consumer")
        
        while True:
            if self.should_stop: break
            
            item = await self.audio_queue.get()
            
            if item is None:
                self.log("End of Audio Stream")
                self.audio_queue.task_done()
                break
                
            filepath = item["filepath"]
            page = item["page"]
            idx = item["sentence_idx"]
            text = item["text"]  # Display text
            
            if self.on_progress:
                self.on_progress(f"Reading Page {page}: {text[:50]}...")
            
            # Play
            # Blocking call (but in an async wrapper context, this blocks the loop? 
            # No, asyncio.to_thread or create_subprocess_exec is needed).
            
            # Using asyncio subprocess
            self.log(f"Playing: {filepath}")
            
            process = await asyncio.create_subprocess_exec(
                "ffplay", "-nodisp", "-autoexit", "-hide_banner", "-loglevel", "panic", filepath,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )
            
            await process.wait()  # Wait for audio to finish
            
            # Update state AFTER successful play
            if self.current_book_path:
                self.state_manager.update_progress(self.current_book_path, page, idx)
            
            # Clean up file
            try:
                os.remove(filepath)
            except:
                pass
                
            self.audio_queue.task_done()
            
        self.log("Playback Finished")
        self.is_playing = False

    def start_bg_music(self):
        """Start background music loop in separate process"""
        if not self.bg_music_path or not os.path.exists(self.bg_music_path):
            return
            
        if self.bg_music_process:
            return  # Already playing
            
        try:
            # Start ffplay with loop and reduced volume
            # -loop 0 means infinite loop
            # -volume 15 means 15% volume (0-100 scale)
            self.bg_music_process = subprocess.Popen(
                [
                    "ffplay",
                    "-nodisp",
                    "-loop", "0",
                    "-volume", "15",
                    "-hide_banner",
                    "-loglevel", "panic",
                    self.bg_music_path
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.log(f"Background music started: {os.path.basename(self.bg_music_path)}")
        except Exception as e:
            self.log(f"Failed to start background music: {e}")
            
    def stop_bg_music(self):
        """Stop background music loop"""
        if self.bg_music_process:
            try:
                self.bg_music_process.terminate()
                self.bg_music_process.wait(timeout=2)
            except:
                try:
                    self.bg_music_process.kill()
                except:
                    pass
            self.bg_music_process = None
            self.log("Background music stopped")

    async def run(self):
        """
        Main entry to run the pipeline.
        """
        self.is_playing = True
        self.should_stop = False
        
        # Start background music if enabled
        self.start_bg_music()
        
        # Gather all tasks
        await asyncio.gather(
            self.producer_text_extraction(),
            self.transformer_tts(),
            self.consumer_playback()
        )
        
        # Stop background music when done
        self.stop_bg_music()

    def stop(self):
        self.should_stop = True
        self.stop_bg_music()
        # Drain queues?
        # For now just flag. logic will break loops.
