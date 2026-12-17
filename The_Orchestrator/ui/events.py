"""
ui/events.py
---
The event vocabulary that flowers between the agent loop and the UI

The run_agent_turn function in loop.py yields these as they happen,
so the UI can render each one the moment it occurs, that makes the
streaming effect. it can stop the whole turn at any time by simply 
breaking out of the loop. The loop itself doesn't actually get 
anything about the console, it only produces these facts.

keeping this in one place should decouple what happens in the loop
and how to it looks in the UI to prevent tech-debt. A future GUI or
even a web front-end will only need to use these same events to work.
"""

from dataclasses import dataclass, field
from typing import Any
@dataclass
class TurnEvent:
    """Base class for every event an agent turn can produce."""
    kind: str = "event"

    def as_dict(self) -> dict:
        """Plain-dict form (should be useful for non-UI logging)"""
        return {
            "kind": self.kind,
            **{f.name: getattr(self, f.name) for f in self.__dataclass_fields__.values()},
        }

@dataclass
class AssistantEvent(TurnEvent):
    """The model produced some prose (a final answer, or commentary)."""

    content: str = ""
    step: int = 0
    final: bool = False

    def __post_init__(self) -> None:
        self.kind = "assistant"

@dataclass
class ToolCallEvent(TurnEvent):
    """The model requester a tool. args is the normalized inpt dict."""

    name: str = ""
    args: dict = field(default_factory=dict)
    step: int = 0
    blocked: bool = False

    def __post_init__(self) -> None:
        self.kind = "tool_call"

@dataclass 
class ToolResultEvent(TurnEvent):
    """A tool call finished (or was blocked) and produced a result string."""
    name: str = ""
    result: str = ""
    step: int = 0
    blocked: bool = False

    def __post_init__(self) -> None:
        self.kind = "tool_result"

@dataclass
class StoppedEvent(TurnEvent):
    """The turn ended by hitting the step cap without a final answer."""

    step: int = 0

    def __post_init__(self) -> None:
        self.kind = "stopped"


@dataclass
class NoticeEvent(TurnEvent):
    """A soft message (e.g. edit_context applied, a repeat blocked)."""

    message: str = ""

    def __post_init__(self) -> None:
        self.kind = "notice"


# Convenience: a payload may carry anything; this alias documents intent.
AnyEvent = TurnEvent