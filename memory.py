# memory.py - Conversation memory for Jarvis

from datetime import datetime
from collections import deque

conversation_history = deque(maxlen=10)
last_opened_file_path = None  # For "write in it" / "save to it" commands

def add_to_memory(user_input, assistant_response):
    """Store a conversation turn"""
    conversation_history.append({
        "timestamp": datetime.now(),
        "user": user_input,
        "assistant": assistant_response
    })
    print(f"💾 Memory: Stored {len(conversation_history)} turns")


def get_recent_context(num_turns=5):
    """Get recent conversation as context string"""
    if not conversation_history:
        return None
    
    # Get last N turns
    recent = list(conversation_history)[-num_turns:]
    
    # Format as context
    context_lines = []
    for turn in recent:
        context_lines.append(f"User: {turn['user']}")
        context_lines.append(f"Jarvis: {turn['assistant']}")
    
    return "\n".join(context_lines)


def set_last_opened_file(path):
    """Track last opened file for 'write in it' commands"""
    global last_opened_file_path
    last_opened_file_path = path

def get_last_opened_file():
    return last_opened_file_path

def clear_memory():
    """Clear conversation history"""
    global last_opened_file_path
    conversation_history.clear()
    last_opened_file_path = None
    print("🗑️ Memory cleared")


def get_memory_summary():
    """Get summary of conversation"""
    if not conversation_history:
        return "No conversation history"
    
    total = len(conversation_history)
    first = conversation_history[0]["timestamp"].strftime("%H:%M")
    last = conversation_history[-1]["timestamp"].strftime("%H:%M")
    
    return f"Conversation: {total} turns from {first} to {last}"