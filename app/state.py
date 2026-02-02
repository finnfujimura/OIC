"""Conversation state management."""

from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path

from app import config


@dataclass
class Message:
    """A single conversation message."""

    role: str  # "user" or "assistant"
    content: str


@dataclass
class ConversationState:
    """Manages conversation history and context."""

    messages: list[Message] = field(default_factory=list)
    system_prompt: str = ""
    field_mode_prompt: str = ""

    def __post_init__(self):
        self._load_prompts()

    def _load_prompts(self) -> None:
        """Load system prompts from files."""
        if config.SYSTEM_PROMPT_PATH.exists():
            self.system_prompt = config.SYSTEM_PROMPT_PATH.read_text().strip()

        if config.FIELD_MODE_PATH.exists():
            self.field_mode_prompt = config.FIELD_MODE_PATH.read_text().strip()

    def get_full_system_prompt(self) -> str:
        """Get combined system prompt with field mode instructions."""
        parts = []
        if self.system_prompt:
            parts.append(self.system_prompt)
        if self.field_mode_prompt:
            parts.append(self.field_mode_prompt)
        return "\n\n".join(parts)

    def add_user_message(self, content: str) -> None:
        """Add a user message to history."""
        self.messages.append(Message(role="user", content=content))

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant message to history."""
        self.messages.append(Message(role="assistant", content=content))

    def get_context_prompt(self, max_messages: int = 4) -> str:
        """
        Build prompt with recent conversation context.

        Args:
            max_messages: Maximum number of recent messages to include

        Returns:
            Formatted prompt string with context
        """
        recent = self.messages[-max_messages:] if self.messages else []

        if not recent:
            return ""

        context_parts = []
        for msg in recent[:-1]:  # All but the last (current) message
            prefix = "User" if msg.role == "user" else "Assistant"
            context_parts.append(f"{prefix}: {msg.content}")

        if context_parts:
            return "Previous context:\n" + "\n".join(context_parts) + "\n\nCurrent query: "

        return ""

    def get_last_user_message(self) -> Optional[str]:
        """Get the most recent user message."""
        for msg in reversed(self.messages):
            if msg.role == "user":
                return msg.content
        return None

    def clear(self) -> None:
        """Clear conversation history."""
        self.messages.clear()

    def message_count(self) -> int:
        """Get total number of messages."""
        return len(self.messages)
