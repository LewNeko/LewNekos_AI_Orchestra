"""
ui/console.py
---
desides how the terminal looks. Everything about how events are drawn lives here.

Design goals (this is the "presentable" half of the task):
- Final model answers are rendered in actual Markdown using the rich library. 
- Tool calls / results are a compact, color-coded, glanceable treatment. 
(Eventual addition will be made when the user can expand/collapse tool calls and results, 
but for now they are just printed in a compact form.)
- a '--no-markdown' flag renders answer verbatim for debugging purposes.

This module only reads the events from events.py and write to the console.
"""

from __future__ import annotations
from rich.console import Console
from rich.markdown import Markdown
from rich.text import Text
from rich.panel import Panel
from rich.markup import escape
#qwen explains that this is one shared console for the whole session.
# and that highlight=False keeps plain code/paths from getting surprise 
# keyword-highlighting on top of our own markdown styling. 
console = Console(highlight=False)

# Markdown Section

# current method (not optimized): if the text contains common 
# Markdown markers we render it as Markdown,
# otherwise we render it as plain text. In the future 
# there will be a more rebust Markdown setup

MD_MARKERS = ("#","```", "**", "-", "__", "##", ">", "[", "]", "(", ")", "+", "!", "~", " -",
              "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "*", "_", "`",
              "\t", "\n", "\r", "\r\n")

def looks_like_markdown(text: str) -> bool:
    """Check if the text contains any common Markdown markers."""
    return any(marker in text for marker in MD_MARKERS)

def render_answer(text: str, render_markdown: bool = True) -> None:
    """
    Render a model answer.
    
    If render_markdown is True and the text bools like Markdown
    we render it. otherwise it is shown as plain text.
    """
    text = (text or "").strip()
    if not text:
        return

    if render_markdown and looks_like_markdown(text):
        console.print(Markdown(text), soft_wrap=False)
    else:
        console.print(text)


# Tool / step rendering

def render_tool_call(name: str,
                      args: dict,
                        step: int, *,
                          blocked: bool = False) -> None:
    """
    One line when the model asks for a tool.
    """
    args_repr=", ".join(f"{k}={short(v)}" for k, v in list(args.items())[:4])
    if len(args) > 4:
        args_repr += ", ..."
    label = f"tool: {name}({args_repr})" if args else f"tool: {name}()"
    if blocked:
        console.print(f" [bold red] blocked[/] [dim]{escape(label)}[/]")
    else:
        console.print(f" [bold cyan] step {step}[/] [dim]{escape(label)}[/]")

def render_tool_result(result: str,
                        blocked: bool = False) -> None:
    """One line summarising a tool's outcome."""
    #qwen added an unused set of parameters. 
    # name: str, step: int, *,
    # I don't know why, but I'll comment them out for now 
    # since it doesn't break anything.
    
    
    #future version of this will have a clickable link to the full result,
    #but for now we just show a short summary of the result
    result = (result or "").strip().replace("\n", " ")
    limit = 240
    if len(result) > limit:
        result = result[:limit] + "..."
    prefix = " blocked " if blocked else " passed "
    console.print(f" [green]{escape(prefix)}[/][dim]{escape(result)}[/]")

def render_notice(message: str) -> None:
    """Render a notice message."""
    console.print(f" [magenta]...[/] [dim]{escape(message)}[/]")

def render_stopped(step: int) -> None:
    """Render a stopped message."""
    console.print(f" [bold yellow] stopped after {step} steps without a final answer[/]")

def short(value: object) -> str:
    """Render a single tool argument compactly and safely."""
    if isinstance(value, str):
        s = value.replace("\n", " ")
        return f'"{s}"' if len(s) <= 60 else f'"{s[:57]}..."'
    return str(value)[:60]

# session chrome

def render_welcome(backend_name: str, backend_label: str) -> None:
    """Render the welcome message for the console."""
    title = Text()
    title.append("The Orchestrator ", style="bold")
    title.append("- child console", style="dim")
    body = (
        f"Backend: [bold]/help[/] [bold]/backends[/] "
        "[bold]/context[/] [bold]/save[/] [bold]/load[/] "
        "[bold]/clear[/] [bold]/new[/] [bold]/md[/] [bold]/exit[/]\n"
        "Edit like a chat box: [dim]Shift+Enter or Ctrl+J for a new line,[/]\n"
        "  [dim]arrows to move, Tab to complete commands, Esc to cancel a send.[/]"
    ) #not all of these actually exist yet
    console.print(Panel(body, title=title, border_style="cyan", expand=False))

def render_goodbye() -> None:
    """Render the goodbye message for the console."""
    console.print("\n[dim]- conversation ended -[/]")

def render_error(exc: BaseException) -> None:
    """Render an error message."""
    console.print(
        Panel(
            f"\n[bold red]{type(exc).__name__}[/]: {escape(str(exc))}",
            title="error",
            border_style="red",
            expand=False,
        )
    )
