"""
ui package
---
Presentation layer for The Orchestrator.
events.py has event vocabulary produced by the agent loop
console.py are how things look in the rendered
renderer.py is the streaming of the rendering of a assistant response.

Nothing actually talks to the model, it just takes the events and draws them onto the screen.
"""

from __future__ import annotations
from .console import (
    console,
    render_answer,
    render_error,
    render_goodbye,
    render_notice,
    render_stopped,
    render_tool_call,
    render_tool_result,
    render_welcome,
)
from .events import (
    AnyEvent,
    AssistantEvent,
    NoticeEvent,
    StoppedEvent,
    ToolCallEvent,
    ToolResultEvent,
    TurnEvent,
)
from .renderer import LiveRenderer

__all__ = [
    "events",
    "console",
    "render_answer",
    "render_error",
    "render_goodbye",
    "render_notice",
    "render_stopped",
    "render_tool_call",
    "render_tool_result",
    "render_welcome",
    "AnyEvent",
    "AssistantEvent",
    "NoticeEvent",
    "StoppedEvent",
    "ToolCallEvent",
    "ToolResultEvent",
    "TurnEvent",
    "LiveRenderer",
]