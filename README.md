# 🤖 JARVIS - Your AI Desktop Companion

JARVIS Banner

**A fully offline, voice-controlled AI assistant that lives on your desktop**

*Powered by LM Studio • Vision-enabled • Context-aware • No hardcoded rules*

[Python 3.9+](https://www.python.org/downloads/)
[Windows](https://www.microsoft.com/windows)
[License: MIT](https://opensource.org/licenses/MIT)

[Features](#-features) • [Quick Start](#-quick-start) • [Installation](#-installation) • [Usage](#-usage) • [Commands](#-voice-commands) • [Architecture](#-architecture)

 
## Working Video
https://github.com/user-attachments/assets/cfad75ab-7286-4536-849c-17a991bd9513
 

---

## 🌟 What Makes JARVIS Special

Unlike traditional voice assistants with hardcoded if/else chains, **JARVIS uses AI for everything**. It understands your intent naturally, remembers conversations, and can even *see* your screen to help debug code, analyze errors, or describe what's happening in a game.

**The Philosophy**: *Let the AI figure it out.* No brittle keyword matching, just natural language understanding powered by local LLMs.

```
You: "open that file I was working on yesterday in the test folder"
Jarvis: "Opening jarvis.txt"  ✓ Remembers context + understands fuzzy requests

You: "what's wrong with this?" [shows error on screen]
Jarvis: "You have a syntax error on line 23 - missing closing parenthesis"  ✓ Vision analysis
```

---

## ✨ Features

### 🎙️ **Natural Voice Control**

- **Zero hardcoded commands** - AI classifies intent from natural speech
- **Conversational memory** - Remembers context across the entire conversation
- **Interrupt mid-sentence** - Say "stop" or "wait" to interrupt Jarvis anytime
- **Context-aware responses** - References previous commands and files

### 👁️ **Vision Intelligence**

- **Screen analysis** - Takes screenshots and understands what you're seeing
- **Code debugging** - Analyzes errors, syntax issues, and stack traces visually
- **Game/app recognition** - Describes gameplay, UI elements, graphs, charts
- **Document reading** - Reads text, forms, and content from any window

### 📁 **Smart File Management**

- **Natural navigation** - "open downloads", "find jarvis file in test folder"
- **Fuzzy search** - Finds files across Desktop, Documents, Downloads automatically
- **Context memory** - "write about yourself in it" (remembers last opened file)
- **Recent file access** - "show recent files in downloads"

### 🚀 **Application Launcher**

- Launch apps by voice: Chrome, VS Code, Discord, Calculator, Spotify, etc.
- Smart app detection across common installation paths
- Close apps by name: "close chrome"

### 🌐 **Web Control** *(Planned: Full browser automation)*

- **Web search** - Opens Google searches in your existing Chrome
- **URL shortcuts** - "open youtube", "open github"
- **Coming soon**: Click search results, navigate pages, fill forms via Selenium

### 🎨 **Floating UI Companion**

- **Baymax-style character** - Animated companion that "watches" your desktop
- **Always-on-top** - Stays visible above taskbar, drag to reposition
- **Visual feedback** - Gentle animations while listening and responding

### 🔊 **System Control**

- **Volume** - "set volume to 50%", "increase volume", "mute"
- **Brightness** - "set brightness to 80%" (laptops only)
- **Keyboard fallback** - Works even if APIs fail

---

## 🎯 Core Principles

1. **AI-First Architecture** - Intent classification via LLM, not regex patterns
2. **Context Awareness** - Maintains conversation memory across all interactions
3. **Graceful Fallbacks** - Multiple methods for each feature (e.g., pycaw → keyboard for volume)
4. **Interruptible by Design** - Real-time speech stopping, instant response
5. **Privacy-Focused** - Runs 100% locally (except Google Voice API for speech recognition)

---

## 🚀 Quick Start

### Prerequisites

- **Windows 10/11**
- **Python 3.9+**
- **LM Studio** with models loaded:
  - Vision: `Qwen3-VL-2B-Instruct-Q4_K_M` (or similar)
  - Text: `phi-3-mini-4k-instruct` (or any fast ~3-4B model)

### 3-Minute Setup

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/jarvis-ai-assistant.git
cd jarvis-ai-assistant

# 2. Create virtual environment
python -m venv venv
.\venv\Scripts\Activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start LM Studio server (default: http://localhost:1234)
# Load Qwen3-VL and phi-3-mini models

# 5. Run JARVIS
python main.py
```

**That's it!** Start talking to Jarvis.

---

## 📦 Installation

### Step 1: Install LM Studio

1. Download [LM Studio](https://lmstudio.ai/)
2. Download these models:
  - **Vision**: `Qwen3-VL-2B-Instruct-Q4_K_M` (2GB)
  - **Text**: `phi-3-mini-4k-instruct` (2.3GB)
3. Start the local server (default port: 1234)

### Step 2: Install Python Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install requirements
pip install -r requirements.txt
```

#### Troubleshooting PyAudio on Windows

If `pip install PyAudio` fails, download pre-compiled wheels:

1. Visit [Gohlke's Python libs](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)
2. Download the `.whl` for your Python version (e.g., `PyAudio‑0.2.14‑cp312‑cp312‑win_amd64.whl`)
3. Install: `pip install PyAudio‑0.2.14‑cp312‑cp312‑win_amd64.whl`

### Step 3: Configure (Optional)

Edit `brain.py` to change models:

```python
VISION_MODEL = "Qwen3-VL-2B-Instruct-Q4_K_M"  # Your vision model
TEXT_MODEL = "phi-3-mini-4k-instruct"          # Your text model
URL = "http://localhost:1234/v1/chat/completions"  # LM Studio endpoint
```

---

## 🎤 Voice Commands

### 🗣️ Natural Language - No Fixed Syntax!

JARVIS uses AI to understand intent. Speak naturally:


| Intent         | Example Commands                                                    |
| -------------- | ------------------------------------------------------------------- |
| **Time**       | "what time is it?", "current time"                                  |
| **Exit**       | "exit", "goodbye", "shut down"                                      |
| **Folders**    | "open desktop", "open downloads", "open test folder in documents"   |
| **Files**      | "open jarvis file", "find report.pdf", "open config in test folder" |
| **Write**      | "write about yourself in jarvis.txt", "save your bio to that file"  |
| **Search**     | "search cats on google", "google python tutorials"                  |
| **URLs**       | "open youtube", "open github", "go to gmail"                        |
| **Apps**       | "open chrome", "launch vs code", "open calculator", "close discord" |
| **Volume**     | "set volume to 50%", "increase volume", "mute", "volume up"         |
| **Brightness** | "set brightness to 80%" (laptops only)                              |
| **Vision**     | "look at this", "what's on my screen", "analyze this error"         |
| **Chat**       | "hello", "tell me a joke", "explain recursion"                      |


### 💡 Advanced Context Examples

```bash
You: "open test folder"
Jarvis: "Opening test"

You: "find jarvis file in it"  # "it" = test folder from context
Jarvis: "Opening jarvis.txt"

You: "write about yourself in it"  # "it" = jarvis.txt from context
Jarvis: "Saved to jarvis.txt"

# Vision with context
You: "I'm getting an error"
Jarvis: "What does it say?"

You: "look at this"  # Takes screenshot
Jarvis: "You have a NameError on line 15 - the variable 'username' is not defined"
```

### ⚡ Interrupt Commands

Say these **anytime** to stop Jarvis mid-sentence:

- "stop"
- "wait"
- "quiet"
- "pause"
- "enough"
- "shut up"

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         JARVIS                              │
│                                                             │
│  ┌──────────┐     ┌──────────┐     ┌──────────┐             │
│  │  Voice   │───▶│   Brain   │───▶│ Commands │             │
│  │  Input   │     │ (Intent) │     │ Execute  │             │
│  └──────────┘     └──────────┘     └──────────┘             │
│       │               │                 │                   │
│       │               ▼                 ▼                   │
│       │         ┌──────────┐      ┌──────────┐              │
│       │         │ LM Studio│      │  System  │              │
│       │         │  (Local) │      │ Controls │              │
│       │         └──────────┘      └──────────┘              │
│       │                                                     │
│       ▼                                                     │
│  ┌──────────┐                                               │
│  │  Speaker │  Windows TTS (Offline)                        │
│  └──────────┘                                               │
│                                                             │
│  ┌──────────────────────────────────────────┐               │
│  │   Floating Baymax UI (Always Visible)    │               │
│  └──────────────────────────────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

### File Structure

```
jarvis/
├── main.py              # Entry point - starts UI, voice loop
├── voice.py             # Speech recognition (Google API)
├── speak.py             # Windows TTS with interrupt support
├── brain.py             # AI intent classification + chat
├── commands.py          # Command execution router
├── memory.py            # Conversation history management
├── screenshot.py        # Screen capture for vision
│
├── file_manager.py      # File/folder operations
├── app_launcher.py      # Launch/close applications
├── system_control.py    # Volume/brightness control
├── ui.py                # Floating Baymax UI
│
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── assets/
    └── baymax.png      # UI character image
```

### Key Components

#### 1. **Voice Input** (`voice.py`)

- Google Speech Recognition API (requires internet)
- Dynamic energy threshold for varied environments
- Interrupt detection - listens for "stop", "wait", etc.

#### 2. **Brain** (`brain.py`)

- **Intent Classification**: AI determines what the user wants (no hardcoded patterns)
- **Vision Analysis**: Sends screenshots to Qwen3-VL for visual understanding
- **Chat**: Conversational responses via phi-3-mini

#### 3. **Commands** (`commands.py`)

- Routes classified intents to appropriate handlers
- No if/else chains - intent-based execution
- Fallback to chat for unrecognized commands

#### 4. **Memory** (`memory.py`)

- Stores last 10 conversation turns
- Provides context to brain for intent classification
- Tracks last opened file for "write in it" commands

#### 5. **System Control** (`system_control.py`)

- **Volume**: pycaw (COM interface) with keyboard fallback
- **Brightness**: WMI (laptops only) with helpful error messages
- Multiple fallback strategies for reliability

---

## 🎨 Customization

### Change Voice Speed/Pitch

Edit `speak.py`:

```python
speaker.Rate = 1    # -10 (slow) to 10 (fast), default 1
speaker.Volume = 75 # 0-100, default 75
```

### Change Models

Edit `brain.py`:

```python
VISION_MODEL = "your-vision-model-name"
TEXT_MODEL = "your-text-model-name"
```

### Add New Apps to Launcher

Edit `app_launcher.py`:

```python
apps = {
    "your_app": [
        program_files / "YourApp" / "YourApp.exe",
    ]
}
```

### Customize Baymax UI

Edit `ui.py`:

```python
size = 140           # Character size
TASKBAR_HEIGHT = 48  # Adjust for your taskbar
```

Replace `assets/baymax.png` with any image you like!

---

## 🔧 Troubleshooting

### "Volume control needs pycaw" (but it's installed!)

**Problem**: Multiple virtual environments.

**Fix**:

```bash
cd path\to\jarvis
.\venv\Scripts\python.exe -m pip install --force-reinstall pycaw comtypes
```

### PyAudio installation fails

**Problem**: No pre-compiled wheel for your Python version.

**Fix**: Download from [Gohlke's site](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)

### Brightness doesn't work

**This is normal on desktop PCs!** Brightness control only works on laptops with WMI-compatible displays.

### LM Studio connection refused

**Problem**: Server not running or wrong port.

**Fix**:

1. Start LM Studio
2. Click "Local Server" → Start
3. Verify URL in `brain.py` matches (default: `http://localhost:1234`)

### Vision processing is slow

**Expected behavior** - Vision models take 30-60 seconds. You'll see:

```
⏳ Vision processing (30-60 seconds, please wait)...
```

Use a smaller model (2B) or quantized version (Q4) for faster results.

### Jarvis keeps mishearing commands

**Solutions**:

- Use headphones (prevents mic from picking up TTS)
- Adjust `energy_threshold` in `voice.py`:
  ```python
  recognizer.energy_threshold = 250  # Lower = more sensitive
  ```
- Speak closer to microphone
- Check Windows microphone settings

---

## 🚀 Roadmap

### ✅ Completed

- Voice control with interrupt
- AI intent classification (no hardcoded patterns)
- Vision analysis
- Conversation memory
- File/folder navigation
- App launching
- Web search
- Volume/brightness control
- Floating UI

### 🔨 In Progress

- **Full browser automation** with Selenium
  - Click search results
  - Navigate pages
  - Fill forms
  - Extract data

### 🎯 Planned

- **Multi-monitor support** - Vision across all screens
- **Clipboard integration** - "copy this", "paste that"
- **Email/calendar** - "read my emails", "schedule meeting"
- **Music control** - Spotify/YouTube playback
- **Smart home** - Control lights, AC (via APIs)
- **Code execution** - "run this script", "debug this"
- **Offline voice recognition** - Replace Google API with Vosk
- **Custom wake word** - "Hey Jarvis" activation

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- **No hardcoded patterns** - Use AI for intent classification
- **Add fallbacks** - Every feature should have a graceful failure mode
- **Test with voice** - Ensure commands work via natural speech
- **Update README** - Document new features and commands

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LM Studio** - For making local LLMs accessible
- **Qwen3-VL** - For incredible vision capabilities at 2GB
- **pycaw** - For Windows audio control
- **Google Speech API** - For reliable speech recognition

---

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/jarvis-ai-assistant/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/jarvis-ai-assistant/discussions)

---

**Built with ❤️ for the AI community By PEDDIREDDY SRIJITH**

*"Sometimes you gotta run before you can walk." - Tony Stark*
