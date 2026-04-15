from __future__ import annotations
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from controller import SearchResult, search_regex, search_literal, validate_pattern

console = Console()


BANNER = """
[bold cyan]Text Editor Simulator[/bold cyan]
[dim]Regex → NFA → DFA  |  KMP Literal DFA[/dim]
Type [bold]quit[/bold] to exit, [bold]mode[/bold] to toggle regex/literal.
"""

HELP = (
    "[bold]Commands:[/bold]\n"
    "  [yellow]mode[/yellow]          Toggle regex / literal mode\n"
    "  [yellow]quit[/yellow]          Exit\n"
    "  [yellow]help[/yellow]          Show this help\n\n"
    "[bold]Regex syntax:[/bold]  a|b  ab  a*  a+  a?  (group)"
)


def _highlight_matches(text: str, positions: list[int], pattern_len: int) -> Text:
    """Return a Rich Text with matched substrings highlighted."""
    rich_text = Text()
    matched = set()
    for start in positions:
        for i in range(start, min(start + pattern_len, len(text))):
            matched.add(i)
    for i, ch in enumerate(text):
        if i in matched:
            rich_text.append(ch, style="bold green on black")
        else:
            rich_text.append(ch)
    return rich_text


def _render_steps_table(result: SearchResult, max_rows: int = 20) -> Table:
    table = Table(title="State Transitions", show_lines=True, expand=False)
    table.add_column("Pos", style="cyan", justify="right")
    table.add_column("Char", style="magenta")
    table.add_column("DFA State IDs", style="white")
    table.add_column("Accept?", justify="center")

    steps = result.steps[-max_rows:]  # show last N to keep display manageable
    for pos, char, state_set, is_accept in steps:
        ids = "{" + ", ".join(str(s.id) for s in sorted(state_set, key=lambda s: s.id)) + "}"
        accept_str = "[bold green]YES[/bold green]" if is_accept else "[dim]no[/dim]"
        table.add_row(str(pos), repr(char), ids, accept_str)
    return table


def _render_result(result: SearchResult) -> None:
    pattern_len = len(result.pattern) if result.mode == "literal" else 1

    # Match highlight panel
    if result.match_positions:
        # For regex mode use approximate highlight width
        hl_len = len(result.pattern) if result.mode == "literal" else len(result.pattern)
        highlighted = _highlight_matches(result.text, result.match_positions, hl_len)
        match_panel = Panel(
            highlighted,
            title=f"[green]Matches: {len(result.match_positions)} found[/green]",
            border_style="green",
        )
    else:
        match_panel = Panel(
            Text(result.text),
            title="[red]No matches found[/red]",
            border_style="red",
        )

    console.print(match_panel)
    console.print(f"[dim]Match start positions:[/dim] {result.match_positions}")

    # Steps table (trimmed)
    if result.steps:
        console.print(_render_steps_table(result))
    else:
        console.print("[dim]No transition steps recorded.[/dim]")


def run_repl() -> None:
    console.print(BANNER)
    mode = "regex"

    while True:
        console.rule(f"[bold]Mode: {mode.upper()}[/bold]")

        # Pattern input
        try:
            pattern = console.input("[bold cyan]Pattern:[/bold cyan] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Bye.[/dim]")
            break

        if pattern.lower() == "quit":
            console.print("[dim]Bye.[/dim]")
            break
        if pattern.lower() == "mode":
            mode = "literal" if mode == "regex" else "regex"
            console.print(f"[yellow]Switched to {mode} mode.[/yellow]")
            continue
        if pattern.lower() == "help":
            console.print(Panel(HELP, title="Help"))
            continue

        err = validate_pattern(pattern, mode)
        if err:
            console.print(f"[red]Invalid pattern:[/red] {err}")
            continue

        # Text input
        try:
            text = console.input("[bold cyan]Text:[/bold cyan]   ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Bye.[/dim]")
            break

        if not text:
            console.print("[red]Text cannot be empty.[/red]")
            continue

        # Run search
        try:
            if mode == "regex":
                result = search_regex(pattern, text)
            else:
                result = search_literal(pattern, text)
        except ValueError as e:
            console.print(f"[red]Error:[/red] {e}")
            continue

        _render_result(result)
        console.print()
