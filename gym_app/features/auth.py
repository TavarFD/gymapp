
from ..core.config import PASSWORD
from ..ui import console, panel, ask, success, error

def login() -> None:
    from ..ui.rich_ui import app_header, app_footer
    # Fixed retry budget for password checks before forced shutdown.
    attempts = 3
    while attempts > 0:
        app_header()
        panel(
            f"[bold]🔒 Enter your password to access the system.[/]\n[dim]You have {attempts} attempt(s) remaining.[/]",
            title="[bold]Login[/]",
            style="panel.border",
        )
        console.print()
        entered = ask("Password", password=True)

        if entered == PASSWORD:
            success("Access granted. Welcome! 🎉")
            console.print()
            app_footer()
            return
        # Decrement attempts only when the password is incorrect.
        attempts -= 1
        error("Incorrect password. Try again.")
        console.print()
        app_footer()
    error("Too many failed attempts. System shutting down.")
    app_footer()
    sys.exit(0)
