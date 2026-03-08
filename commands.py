import webbrowser
import datetime
from speak import speak_async, stop_speaking
from brain import ask_brain, classify_intent
from screenshot import capture_screen
from memory import add_to_memory, get_recent_context, set_last_opened_file, get_last_opened_file
from file_manager import open_folder, find_file, open_file, list_recent_files, get_common_folders, find_folder, write_to_file
from app_launcher import launch_app, close_app
try:
    from system_control import change_volume, set_volume_percent, set_brightness_percent
    HAS_SYSTEM_CONTROL = True
except ImportError:
    HAS_SYSTEM_CONTROL = False
    def change_volume(*a): return False, "Install pycaw: pip install pycaw comtypes"
    def set_volume_percent(*a): return False, "Install pycaw: pip install pycaw comtypes"
    def set_brightness_percent(*a): return False, "Install pywin32 for brightness"

# Search uses webbrowser to open in EXISTING Chrome (user's opened browser)
# Selenium opens a separate Chrome - not used for search to avoid duplicate windows


def _execute_by_intent(intent_data, command):
    """Execute based on AI-classified intent - no hardcoded keyword chains"""
    intent = intent_data.get("intent", "chat")
    
    # === TIME ===
    if intent == "time":
        now = datetime.datetime.now().strftime("%H:%M")
        speak_async(f"The time is {now}")
        add_to_memory(command, f"The time is {now}")
        return True

    # === EXIT ===
    if intent == "exit":
        speak_async("Goodbye")
        return False

    # === OPEN FOLDER ===
    if intent == "open_folder":
        folder = intent_data.get("folder", "").lower().replace(" ", "")
        subfolder = intent_data.get("subfolder", "").strip()
        if folder:
            success, message = open_folder(folder, subfolder=subfolder if subfolder else None)
            speak_async(message)
            add_to_memory(command, message)
        else:
            speak_async("Which folder would you like to open?")
        return True

    # === OPEN FILE ===
    if intent == "open_file":
        filename = intent_data.get("filename", command.replace("open", "").strip())
        in_folder = intent_data.get("in_folder", "").strip()
        if filename:
            speak_async(f"Looking for {filename}")
            files = find_file(filename, in_folder=in_folder if in_folder else None)
            if files:
                success, message = open_file(files[0])
                set_last_opened_file(files[0])
                speak_async(message)
                add_to_memory(command, message)
            else:
                speak_async(f"Could not find {filename}")
        return True

    # === OPEN URL / WEBSITE ===
    if intent == "open_url":
        site = intent_data.get("site", "").lower()
        urls = {"youtube": "https://youtube.com", "google": "https://google.com", "gmail": "https://gmail.com", "github": "https://github.com"}
        url = urls.get(site) or f"https://{site}.com" if site else None
        if url:
            webbrowser.open(url)
            speak_async(f"Opening {site}")
            add_to_memory(command, f"Opening {site}")
        return True

    # === RECENT FILES ===
    if intent == "recent_files":
        folder = intent_data.get("folder", "downloads").lower()
        files = list_recent_files(folder, count=5)
        if files:
            names = ", ".join([f.name for f in files[:3]])
            speak_async(f"Recent files: {names}")
        else:
            speak_async(f"No recent files in {folder}")
        add_to_memory(command, f"Recent files in {folder}")
        return True

    # === SEARCH (Google) ===
    if intent == "search":
        query = intent_data.get("query", command.replace("search", "").replace("google", "").replace("for", "").strip())
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
            speak_async(f"Searching for {query}")
            add_to_memory(command, f"Searching for {query}")
        return True

    # === SEARCH ON SPECIFIC SITE (YouTube uses Selenium to keep driver alive) ===
    if intent == "search_site":
        from browser_control import search_youtube
        site = intent_data.get("site", "youtube").lower().strip()
        query = intent_data.get("query", "").strip()
        if not query or query in ("context", "him", "it", "this"):
            import re as _re
            ctx = get_recent_context(num_turns=3) or ""
            words = _re.findall(r'\b(?!search|open|find|on|in|youtube|google|the|for|me)\w{3,}\b', ctx.lower())
            query = " ".join(words[-3:]) if words else "trending"
        if site == "youtube":
            success, message = search_youtube(query)
            speak_async(message)
        else:
            site_urls = {
                "amazon": f"https://www.amazon.in/s?k={query.replace(' ', '+')}",
                "reddit": f"https://www.reddit.com/search/?q={query.replace(' ', '+')}",
            }
            url = site_urls.get(site, f"https://www.{site}.com/search?q={query.replace(' ', '+')}")
            webbrowser.open(url)
            speak_async(f"Searching {site} for {query}")
        add_to_memory(command, f"Searched {site} for {query}")
        return True

    # === PLAY VIDEO ===
    if intent == "play_video":
        from browser_control import play_youtube_video
        index = int(intent_data.get("index", 1))
        success, message = play_youtube_video(index)
        speak_async(message)
        add_to_memory(command, message)
        return True

    # === VOLUME / BRIGHTNESS ===
    if intent == "change_volume":
        direction = intent_data.get("direction", "up").lower()
        success, message = change_volume(direction)
        speak_async(message)
        add_to_memory(command, message)
        return True

    if intent == "set_volume":
        percent_str = intent_data.get("percent", "50")
        digits = "".join(ch for ch in str(percent_str) if ch.isdigit())
        percent = int(digits) if digits else 50
        success, message = set_volume_percent(percent)
        speak_async(message)
        add_to_memory(command, message)
        return True

    if intent == "set_brightness":
        percent_str = intent_data.get("percent", "50")
        digits = "".join(ch for ch in str(percent_str) if ch.isdigit())
        percent = int(digits) if digits else 50
        success, message = set_brightness_percent(percent)
        speak_async(message)
        add_to_memory(command, message)
        return True

    # === LAUNCH APP ===
    if intent == "launch_app":
        app = intent_data.get("app", "").lower().replace(" ", "")
        # Redirect misclassified volume/brightness commands
        if "volume" in app or "brightness" in app:
            if "brightness" in app:
                digits = "".join(ch for ch in command if ch.isdigit())
                percent = int(digits) if digits else 50
                success, message = set_brightness_percent(percent)
            elif "increase" in command or "up" in command:
                success, message = change_volume("up")
            elif "decrease" in command or "down" in command:
                success, message = change_volume("down")
            elif "mute" in command:
                success, message = change_volume("mute")
            else:
                digits = "".join(ch for ch in command if ch.isdigit())
                percent = int(digits) if digits else 50
                success, message = set_volume_percent(percent)
            speak_async(message)
            add_to_memory(command, message)
            return True
        # Normalize app names
        app_map = {"google chrome": "chrome", "vs code": "vscode", "visual studio code": "vscode", "calc": "calculator"}
        app = app_map.get(app, app)
        if app:
            success, message = launch_app(app)
            speak_async(message)
            add_to_memory(command, message)
        return True

    # === CLOSE APP ===
    if intent == "close_app":
        app = intent_data.get("app", "").lower().replace(" ", "")
        if app:
            success, message = close_app(app)
            speak_async(message)
            add_to_memory(command, message)
        return True

    # === WRITE FILE ===
    if intent == "write_file":
        filename = intent_data.get("filename", "").strip() or "jarvis"
        in_folder = intent_data.get("in_folder", "").strip()
        content_type = intent_data.get("content", "").lower()
        filepath = get_last_opened_file()
        if filepath is None:
            files = find_file(filename, in_folder=in_folder if in_folder else None)
            filepath = files[0] if files else None
        if filepath is None:
            # Create new file in test folder if specified
            from pathlib import Path
            test_folder = find_folder(in_folder) if in_folder else None
            if test_folder:
                fname = filename if "." in filename else f"{filename}.txt"
                filepath = test_folder / fname
        if filepath is None:
            speak_async("Which file should I write to? Open it first or say the filename.")
            return True
        # Ask brain to generate "about itself" content
        if "about_self" in content_type or "yourself" in content_type or not content_type:
            prompt = "Write a short paragraph (3-5 sentences) about yourself as Jarvis, an AI desktop assistant. Include: voice-controlled, helps with files/folders/search, vision, memory. Be concise. Output ONLY the paragraph, no quotes or labels."
            content = ask_brain(prompt, max_tokens=200)
        else:
            content = ask_brain(f"Write content for: {content_type}")
        success, message = write_to_file(filepath, content)
        speak_async(message)
        add_to_memory(command, message)
        return True

    # === VISION ===
    if intent == "vision":
        speak_async("Let me see")
        path = capture_screen()
        if not path:
            speak_async("Could not capture screen")
            return True
        # Strip filler words, keep the actual question
        clean_cmd = command.lower()
        for filler in ["can you", "please", "jarvis", "look at", "analyse", "analyze", 
                       "this", "my", "screen", "on my screen", "what do you see"]:
            clean_cmd = clean_cmd.replace(filler, "").strip()
        if not clean_cmd or len(clean_cmd) < 4:
            clean_cmd = "Describe what you see in detail."
        response = ask_brain(clean_cmd, image_path=path, max_tokens=300)
        speak_async(response)
        add_to_memory(command, response)
        return True

    # === CHAT (default) ===
    context = get_recent_context()
    if context:
        full_prompt = f"Previous conversation:\n{context}\n\nUser: {command}\n\nRespond naturally."
    else:
        full_prompt = command
    response = ask_brain(full_prompt)
    speak_async(response)
    add_to_memory(command, response)
    return True


def execute(command):
    """Execute commands via AI intent classification - uses memory for context"""
    if not command or not command.strip():
        return True

    try:
        context = get_recent_context()
        intent_data = classify_intent(command, context=context)
        return _execute_by_intent(intent_data, command)
    except Exception as e:
        print(f"⚠️ Intent failed: {e}")
        # Fallback: minimal keyword check when LM Studio may be down
        cmd = command.lower()
        if "time" in cmd:
            now = datetime.datetime.now().strftime("%H:%M")
            speak_async(f"The time is {now}")
            return True
        if "exit" in cmd or "goodbye" in cmd:
            speak_async("Goodbye")
            return False
        # Try chat (may fail if LM Studio down)
        try:
            return _execute_by_intent({"intent": "chat"}, command)
        except Exception:
            speak_async("I'm having trouble connecting. Is LM Studio running?")
            return True