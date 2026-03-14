"""
Rich terminal UI for Gym Billing System.
Provides panels, tables, styled prompts, and consistent theming.
"""


from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich import box
from rich.theme import Theme
from rich.text import Text
from rich.align import Align
from rich.style import Style
from rich.markdown import Markdown
from rich.emoji import Emoji

# Theme constants
MENU_BG = "menu.bg"
TABLE_HEADER = "table.header"

# Expanded theme: more vibrant and expressive
theme = Theme({
    "app.title": "bold magenta blink",
    "app.subtitle": "italic bright_cyan",
    "success": "bold green",
    "error": "bold red",
    "warning": "bold yellow",
    "info": "bold blue",
    "muted": "dim white",
    "menu.bg": "on blue",
    "menu.item": "bold white",
    "menu.selected": "bold yellow on magenta",
    "header": "bold white on magenta",
    "footer": "bold white on blue",
    "input.label": "bold bright_cyan",
    "input.text": "bold white",
    TABLE_HEADER: "bold magenta",
    "table.row": "white",
    "table.altrow": "bright_black",
    "panel.border": "bright_magenta",
    "panel.bg": "on black",
})

console = Console(theme=theme)


def app_header() -> None:
    """Prints a colorful app header with emoji."""
    # Print header with markup styles interpreted
    console.print()
    console.print(Panel(
        "\n💪 [app.title]GYM ON THE ROCK[/] [app.subtitle]Billing System[/] 🏋️\n",
        style="header",
        box=box.HEAVY,
        padding=(1, 2),
    ), justify="center")


def app_footer() -> None:
    """Prints a colorful footer."""
    # Print footer with markup styles interpreted
    console.print(Panel(
        "[footer]Press [bold yellow]Ctrl+C[/] to exit at any time.  |  [bold magenta]Stay Strong![/] 💥[/]",
        style="footer",
        box=box.ROUNDED,
        padding=(0, 1),
    ), justify="center")



def clear_screen() -> None:
    """Clear terminal, show header and footer."""
    console.clear()
    app_header()



def rule(title: str = "") -> None:
    """Print a horizontal rule, optionally with a title and emoji."""
    if title:
        console.rule(f"[app.title]✨ {title} ✨[/]")
    else:
        console.rule("[app.title]───────────────────────────────[/]")



def panel(content: str, title: str = "", style: str = "panel.border") -> None:
    """Render content inside a vibrant bordered panel."""
    console.print(Panel(
        content,
        title=f"[bold magenta]{title}[/]" if title else None,
        border_style=style,
        box=box.DOUBLE,
        padding=(1, 2),
        style="panel.bg"
    ))



def menu_panel(title: str, items: list[str], style: str = MENU_BG, selected: int = -1) -> None:
    """Render a numbered menu in a vibrant panel with emoji."""
    emoji_list = ["🏃", "➕", "🗓️", "👨‍🏫", "📊", "🚪"]
    lines = []
    for i, item in enumerate(items, 1):
        emoji = emoji_list[i-1] if i-1 < len(emoji_list) else "•"
        if i == selected:
            lines.append(f"[menu.selected]{emoji} {i}. {item}[/]")
        else:
            lines.append(f"[menu.item]{emoji} {i}. {item}[/]")
    console.print(Panel(
        "\n".join(lines),
        title=f"[bold magenta]{title}[/]",
        border_style=style,
        box=box.HEAVY,
        padding=(1, 2),
        style=MENU_BG
    ))



def table_from_rows(columns: list[str], rows: list[tuple], title: str = "") -> None:
    """Print a Rich table with alternating row colors and a vibrant header."""
    table = Table(show_header=True, header_style=TABLE_HEADER, box=box.DOUBLE_EDGE, title=title or None, row_styles=["table.row", "table.altrow"])
    for col in columns:
        table.add_column(col, style=TABLE_HEADER)
    for row in rows:
        table.add_row(*[str(c) for c in row])
    console.print(table)



def success(msg: str) -> None:
    console.print(f"[success]✅ {msg}[/]")



def error(msg: str) -> None:
    console.print(f"[error]❌ {msg}[/]")



def warning(msg: str) -> None:
    console.print(f"[warning]⚠️ {msg}[/]")



def info(msg: str) -> None:
    console.print(f"[info]ℹ️ {msg}[/]")



def ask(prompt_text: str, default: str = "", password: bool = False) -> str:
    """Styled text input with color label."""
    label = f"[input.label]{prompt_text}[/]"
    if password:
        return Prompt.ask(label, password=True, default=default or None)
    return Prompt.ask(label, default=default or None)



def ask_choice(prompt_text: str, choices: list[str] | None = None) -> str:
    """Styled prompt; optional choices for validation."""
    label = f"[input.label]{prompt_text}[/]"
    return Prompt.ask(label, choices=choices) if choices else ask(prompt_text)


# ---------------------------------------------------------------------------
# Backward compatibility: same names as old ui.py so callers can swap
# ---------------------------------------------------------------------------


def clear_line() -> None:
    """Divider line (kept for compatibility)."""
    console.print("[muted]───────────────────────────────────────────────[/]")



def prompt_enter() -> None:
    """Wait for Enter (styled, with emoji)."""
    console.print()
    Prompt.ask("[muted]⏎ Press Enter to continue...[/]", default="")
