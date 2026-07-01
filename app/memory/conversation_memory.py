"""Conversation Memory Module.

Provides a simple in-memory store for the last N conversation turns.
Thread-safe for single-process usage.
"""

from collections import deque
from typing import Any
from datetime import datetime

_MAX_HISTORY = 10  # 5 turns (user + assistant pairs)

# Global in-memory store: list of dicts like {"role": "user", "content": "...", "timestamp": "..."}
_memory: deque[dict[str, Any]] = deque(maxlen=_MAX_HISTORY)


def add_message(role: str, content: str) -> None:
    """Add a message to the conversation history."""
    _memory.append({
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })


def get_messages(limit: int = 5) -> list[dict[str, Any]]:
    """Return the last `limit` conversation turns as a list.

    Each turn contains: role, content, timestamp.
    """
    return list(_memory)[-limit:]


def get_messages_for_llm(limit: int = 5) -> list[dict[str, str]]:
    """Return messages formatted for the OpenAI/Groq API chat format."""
    msgs = get_messages(limit)
    return [{"role": m["role"], "content": m["content"]} for m in msgs]


def get_messages_for_response() -> list[dict[str, Any]]:
    """Return raw history for REST response."""
    return list(_memory)


def clear_history() -> None:
    """Clear the conversation history."""
    _memory.clear()


def fetch_history(n: int = 5) -> list[dict[str, Any]]:
    """Alias for get_messages."""
    return get_messages(n)
