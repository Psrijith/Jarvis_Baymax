import speech_recognition as sr

recognizer = sr.Recognizer()


# Energy threshold - lower = more sensitive to quiet speech
recognizer.energy_threshold = 250
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 1.0  # Wait 1s of silence before ending phrase (avoids cutting off mid-sentence)

# Broad interrupt phrases - catch variations and when mic picks up TTS echo mixed with "stop"
INTERRUPT_PHRASES = [
    "stop", "quiet", "shut up", "pause", "enough", "wait", "hold on",
    "cancel", "never mind", "stop talking", "be quiet", "silence",
    "shush", "cut it out", "that's enough", "just stop", "please stop",
    "ok stop", "okay stop", "stop it", "stop now", "halt", "mute"
]

def _is_interrupt(text):
    """Check if recognized text is an interrupt command"""
    if not text or not text.strip():
        return False
    t = text.lower().strip()
    # Any phrase contained in what we heard (catches "stop" even if mixed with echo)
    for phrase in INTERRUPT_PHRASES:
        if phrase in t:
            return True
    # Single words
    words = t.split()
    if any(w in ["stop", "wait", "quiet", "pause", "enough", "halt", "shush"] for w in words):
        return True
    return False

def listen(interrupt_on_sound=True, phrase_time_limit=6, interrupt_mode=False):
    """
    Listen for speech. When interrupt_on_sound=True and user says
    'stop', 'wait', etc., immediately stops TTS and returns None.
    """
    mic_index = 2
    if mic_index is None:
        print("❌ No microphone found")
        return None
    
    # When TTS is playing: faster response for "stop" - shorter pause, shorter max phrase
    if interrupt_mode:
        recognizer.pause_threshold = 0.6
    else:
        recognizer.pause_threshold = 1.0
        
    try:
        with sr.Microphone(device_index=mic_index) as source:
            print("🎤 Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.2)
            timeout = 5 if interrupt_mode else 8
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

        print("🧠 Processing...")
        text = recognizer.recognize_google(audio)
        
        if interrupt_on_sound and text:
            if _is_interrupt(text):
                from speak import stop_speaking
                stop_speaking()
                print("⏹️  Interrupted!")
                return "__INTERRUPTED__"
        
        return text.lower() if text else None

    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except Exception as e:
        print(f"❌ Listen error: {e}")
        return None