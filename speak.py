import win32com.client
import pythoncom
import threading
import time
import re

# SAPI flags: 1=async, 2=purge before speak (interrupt)
SVSFLAGS_ASYNC = 1
SVSFPURGE_BEFORE_SPEAK = 2

class JarvisSpeaker:
    def __init__(self):
        self.is_speaking = False
        self.should_stop = False
        self.current_thread = None
        self._speaker = None  # Keep reference for interrupt
        
    def _init_speaker(self):
        pythoncom.CoInitialize()
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Rate = 1
        speaker.Volume = 75  # Lower volume = less echo into mic when you say "stop"
        
        voices = speaker.GetVoices()
        for i in range(voices.Count):
            voice = voices.Item(i)
            if "zira" in voice.GetDescription().lower():
                speaker.Voice = voice
                break
        
        return speaker
    
    def _split_into_chunks(self, text):
        """Split into smaller chunks (phrases) for faster interrupt response"""
        # Split on sentence boundaries first
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            # Further split long sentences by commas for more interrupt points
            if len(s) > 80:
                parts = re.split(r'(?<=[,;:])\s+', s)
                chunks.extend([p.strip() for p in parts if p.strip()])
            else:
                chunks.append(s)
        return chunks
    
    def speak_async(self, text):
        """Speak with real-time interrupt support (mid-sentence)"""
        self.stop_speaking()
        time.sleep(0.15)
        
        def run():
            try:
                self.is_speaking = True
                self.should_stop = False
                speaker = self._init_speaker()
                self._speaker = speaker
                
                chunks = self._split_into_chunks(text)
                
                for i, chunk in enumerate(chunks):
                    if self.should_stop:
                        print("⏹️  Speech interrupted")
                        break
                    
                    print(f"🔊 [{i+1}/{len(chunks)}] {chunk}")
                    # Async speak - returns immediately
                    speaker.Speak(chunk, SVSFLAGS_ASYNC)
                    
                    # Poll until done or interrupted (check every 80ms for responsive interrupt)
                    while True:
                        if self.should_stop:
                            speaker.Speak("", SVSFPURGE_BEFORE_SPEAK)  # Immediate stop
                            break
                        try:
                            # WaitUntilDone(ms) - returns True when done
                            if speaker.WaitUntilDone(80):
                                break
                        except Exception:
                            break
                    
                    if self.should_stop:
                        break
                    time.sleep(0.05)
                
            except Exception as e:
                print(f"❌ Speech error: {e}")
            finally:
                self.is_speaking = False
                self.should_stop = False
                self._speaker = None
                pythoncom.CoUninitialize()
        
        self.current_thread = threading.Thread(target=run, daemon=True)
        self.current_thread.start()
    
    def stop_speaking(self):
        """Stop speech immediately (including mid-sentence)"""
        self.should_stop = True
        # The run() thread checks should_stop and purges from its own COM thread
        if self.current_thread and self.current_thread.is_alive():
            self.current_thread.join(timeout=1.5)
        self.is_speaking = False

jarvis_speaker = JarvisSpeaker()

def speak_async(text):
    jarvis_speaker.speak_async(text)

def stop_speaking():
    jarvis_speaker.stop_speaking()