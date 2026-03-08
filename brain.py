import requests
import base64

URL = "http://localhost:1234/v1/chat/completions"
VISION_MODEL = "Qwen3-VL-2B-Instruct-Q4_K_M"
TEXT_MODEL = "phi-3-mini-4k-instruct"


def clean_response(text):
    for marker in ["BEGININPUT","ENDINPUT","BEGININSTRUCTION","ENDINSTRUCTION",
                   "<|assistant|>","<|endoftext|>","<|im_start|>","<|im_end|>"]:
        text = text.replace(marker, "")
    lines = [l.strip() for l in text.split('\n')]
    return ' '.join(l for l in lines if l).strip()


def image_to_base64(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')


def classify_intent(command, context=None):
    system = """You classify voice commands. Reply ONLY in this exact format:
INTENT:<type>|PARAMS:<key:value,key:value>

Types: time, exit, open_folder, open_file, open_url, recent_files, search, search_site, play_video, write_file, set_volume, change_volume, set_brightness, launch_app, close_app, vision, chat

Params: folder, subfolder, app, query, filename, site, index, in_folder, percent, direction(up|down|mute)

VOLUME RULES:
- "set volume to X" / "volume to X" = set_volume with percent:X
- "increase/volume up/louder" = change_volume direction:up
- "decrease/volume down/quieter" = change_volume direction:down
- "mute/unmute" = change_volume direction:mute

Examples:
"what time" -> INTENT:time
"open desktop" -> INTENT:open_folder|PARAMS:folder:desktop
"open downloads" -> INTENT:open_folder|PARAMS:folder:downloads
"open test folder inside downloads" -> INTENT:open_folder|PARAMS:folder:downloads,subfolder:test
"open jarvis.txt" -> INTENT:open_file|PARAMS:filename:jarvis.txt
"open jarvis in test folder" -> INTENT:open_file|PARAMS:filename:jarvis,in_folder:test
"open youtube" -> INTENT:open_url|PARAMS:site:youtube
"open google" -> INTENT:open_url|PARAMS:site:google
"search cats" -> INTENT:search|PARAMS:query:cats
"search mr beast on youtube" -> INTENT:search_site|PARAMS:query:mr beast,site:youtube
"search mrbeast youtube" -> INTENT:search_site|PARAMS:query:mrbeast,site:youtube
"search him on youtube" -> INTENT:search_site|PARAMS:query:context,site:youtube
"play first video" -> INTENT:play_video|PARAMS:index:1
"open second video" -> INTENT:play_video|PARAMS:index:2
"open any video" -> INTENT:play_video|PARAMS:index:1
"open chrome" -> INTENT:launch_app|PARAMS:app:chrome
"close chrome" -> INTENT:close_app|PARAMS:app:chrome
"set volume to 20" -> INTENT:set_volume|PARAMS:percent:20
"volume up" -> INTENT:change_volume|PARAMS:direction:up
"mute" -> INTENT:change_volume|PARAMS:direction:mute
"set brightness to 50" -> INTENT:set_brightness|PARAMS:percent:50
"recent files in downloads" -> INTENT:recent_files|PARAMS:folder:downloads
"write about yourself" -> INTENT:write_file|PARAMS:content:about_self
"look at this" -> INTENT:vision
"analyse this graph" -> INTENT:vision
"what do you see" -> INTENT:vision
"can you see my screen" -> INTENT:vision
"hello" -> INTENT:chat
"tell me a joke" -> INTENT:chat"""

    user_msg = command
    if context:
        user_msg = (
            f"Context (recent conversation):\n{context}\n\n"
            f"User now says: {command}\n\n"
            f"NOTE: If context shows Jarvis recently analysed a screen/image/graph/chart, "
            f"and this looks like a follow-up question about it (not a new command), use INTENT:vision."
        )

    try:
        r = requests.post(URL, json={
            "model": TEXT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user_msg}
            ],
            "temperature": 0.1,
            "max_tokens": 60
        }, timeout=15)
        raw = r.json()["choices"][0]["message"]["content"].strip()
        out = {"intent": "chat"}
        if "INTENT:" in raw:
            for p in raw.split("|"):
                if p.startswith("INTENT:"):
                    out["intent"] = p.replace("INTENT:", "").strip().lower()
                elif p.startswith("PARAMS:"):
                    for kv in p.replace("PARAMS:", "").strip().split(","):
                        if ":" in kv:
                            k, v = kv.split(":", 1)
                            out[k.strip()] = v.strip()
        return out
    except Exception as e:
        print(f"⚠️ Intent error: {e}")
    return {"intent": "chat"}


def ask_brain(user_message, image_path=None, max_tokens=100):
    model = VISION_MODEL if image_path else TEXT_MODEL
    messages = []

    if image_path:
        # Qwen3-VL: NO system prompt, image FIRST, then text
        image_b64 = image_to_base64(image_path)
        messages.append({
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}},
                {"type": "text",      "text": user_message + " Answer in 1-2 sentences only."}
            ]
        })
    else:
        messages = [
            {"role": "system", "content": "You are Jarvis, a helpful AI assistant. Keep responses short and clear. Max 2 sentences."},
            {"role": "user",   "content": user_message}
        ]

    try:
        timeout = 90 if image_path else 30
        if image_path:
            print("⏳ Vision processing...")
        response = requests.post(URL, json={
            "model": model,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": max_tokens
        }, timeout=timeout)
        result = response.json()
        if "error" in result:
            print(f"❌ {result['error'].get('message')}")
            return "I encountered an error"
        raw = result["choices"][0]["message"]["content"]
        print(f"📝 {raw}\n")
        return clean_response(raw) if raw.strip() else "I couldn't process that"
    except requests.exceptions.Timeout:
        return "That took too long, please try again"
    except Exception as e:
        print(f"❌ Brain error: {e}")
        return "I'm having trouble thinking right now"