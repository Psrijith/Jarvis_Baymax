from voice import listen
from commands import execute
from speak import speak_async, stop_speaking, jarvis_speaker
import time

def main():
    print("=" * 50)
    print("🚀 JARVIS STARTING...")
    print("=" * 50)
    
    try:
        # Start floating Baymax-style UI
        try:
            from ui import start_ui
            start_ui()
            print("👀 Floating UI started")
        except Exception as e:
            print(f"⚠️ UI skipped: {e}")
        
        speak_async("Jarvis activated")
        time.sleep(2)  # Give time for speech to start
        
        print("\n💡 Say 'stop' or 'wait' to interrupt. Tip: Use headphones so the mic hears you clearly.\n")
        print("=" * 50)
        
        running = True
        while running:
            try:
                # When TTS playing: faster interrupt (5s max), shorter pause
                phrase_limit = 5 if jarvis_speaker.is_speaking else 12
                interrupt_mode = jarvis_speaker.is_speaking
                command = listen(interrupt_on_sound=True, phrase_time_limit=phrase_limit, interrupt_mode=interrupt_mode)
                
                if command == "__INTERRUPTED__":
                    print("✅ Interrupted! Listening for next command...")
                elif command:
                    print(f"✅ You said: {command}")
                    running = execute(command)
                else:
                    print("⏸️  No command detected, listening again...")
                    
            except Exception as e:
                print(f"⚠️  Loop error: {e}")
                time.sleep(1)
                
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
        speak_async("Goodbye")
        time.sleep(1)
        
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()