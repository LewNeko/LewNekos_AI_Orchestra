"""
ui/renderer.py
---
The streaming half of the UI

LiveRenderer wraps rich.live.Live and re-renders a Markdown document 
event time a new token arrives. The model's answer flows to the console
as it is generated instead of appear all at once. When the turn ends we finalize
the live view and print the fully-rendered answer as the permanent record
in the transcript.

Why a dedicated object?
- it owns the live context so streaming state never leaks between turns.
- It is (supposed to be) interruptible, so if the user interrupts
mid-generation we sto the live view and don't get stuck with a half-drawn frame
on the screen.

The renderer does not know anything about the model or the tools; it only knows 
that some text is arrive and to show it / stop showing it."""
# currently there's a bug with it rendering the final answer twice,
# once in live rendering and then again all at once

from __future__ import annotations

from contextlib import suppress

from rich.live import Live
from rich.markdown import Markdown
from rich.status import Status
from rich.text import Text
from rich.segment import Segment, Segments
from .console import console, render_answer 
#Console(highlight=False) and render_answer are imported from console.py

class LiveRenderer:
    """
    Renders a streaming assistant answer with rich.
    """
    def __init__(self, render_markdown: bool = True, spinner: str = "dots") -> None:
        self.buffer: list[str] = []
        self.render_md = render_markdown
        self.live: Live | None = None
        self.status: Status | None = None
        self.spinner = spinner
        self.started = False

    # internal helperes
    def tail(self) -> Segments:
        lines = console.render_lines(self.body(), pad=False)
        keep = max(console.height - 2, 1)
        return Segments([s for line in lines[-keep:] for s in (*line, Segment.line())])
        # noted placed a changed self.body() to self.tail().
        # with this a 30 line answer on a 10 line screen should print once
        
    def body(self) -> Markdown | Text:
        blob = "".join(self.buffer)
        if self.render_md:
            return Markdown(blob)
        return Text(blob)
    
    def ensure_live(self) -> None:
        if self.live is not None:
            return
        # A transient status shows "thinking..." while we wait for the first
        # token (which can take a while on a big local model). 
        if self.status is None:
            self.status = Status("model is thinking...", spinner=self.spinner, console=console)
        if self.status.start: #qwen wrote if self.status.is_started for some reason
            #noticed that self.live.is_started is a thing my linter accepted, hallucination?
            with suppress(Exception):
                self.status.stop()
        self.live = Live(
            self.tail(), #changed from self.body()
            console=console,
            screen=False,
            auto_refresh=True,
            transient=True, # live view is temporary; final print is permanent
            refresh_per_second=12,
        )
        self.live.start()
        self.started = True

    def stop_live(self) -> None:
        if self.status is not None and self.status.start:
            with suppress(Exception):
                self.status.stop()
        if self.live is not None and self.live.start:
            with suppress(Exception):
                self.live.stop()
        self.live = None
        self.started = False

    # public API

    def on_token(self, text: str) -> None:
        """Feed a chunk of streaming text; the live view updates immediately."""
        if not text:
            return
        self.buffer.append(text)
        self.ensure_live()
        if self.live is not None:
            self.live.update(self.tail()) #changed from self.live.update(self.body())


    def on_thinking(self) -> None:
        """Called before a model request so the spinner appears immediately."""
        if self.live is None:
            if self.status is None:
                self.status = Status("model is thinking…", spinner=self.spinner, console=console)
            if not self.status.start:
                self.status.start()

    def on_idle(self) -> None:
        """Called when we are about to do something else (tool call) — stop spinner."""
        if self.status is not None and self.status.start:
            with suppress(Exception):
                self.status.stop()
        # keep the live buffer intact; we resume if more tokens arrive

    def finalize(self, full_text: str | None = None) -> None:
        """
        End the live view and print the final answer as the permanent record.

        ``full_text`` is the authoritative final answer (may be longer than the
        streamed buffer if the model emitted content after the last token we saw,
        e.g. when the backend does not stream). Falls back to the buffered text.
        """
        self.stop_live()
        text = (full_text or "".join(self.buffer)).strip()
        if text:
            console.print()  # breathing room after the live region
            render_answer(text, render_markdown=self.render_md)
            console.print()
        self.buffer = []
        self.started = False

    def abort(self, reason: str = "interrupted") -> None:
        """Stop the live view without printing a final answer (user hit Esc)."""
        self.stop_live()
        # Print whatever we got so far, dimmed, so it is clear it was cut off.
        partial = "".join(self.buffer).strip()
        if partial:
            console.print()
            console.print("[yellow]— interrupted; showing partial answer —[/]")
            render_answer(partial, render_markdown=self.render_md)
            console.print()
        self.buffer = []
        self.started = False

    # context manager

    def __enter__(self) -> "LiveRenderer":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        if exc_type is not None:
            self.abort(f"\nerror: {exc}")
        else:
            self.finalize()
        return False
