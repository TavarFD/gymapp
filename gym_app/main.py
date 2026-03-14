from rich.panel import Panel
from rich import box

from .core.models import seed_default_data
from .features.auth import login
from .features.members import check_in_member, add_members
from .features.reports import print_reports
from .features.sessions import add_or_update_session, add_instructor
from .ui import clear_screen, rule, menu_panel, ask, success, error, prompt_enter, console
from .ui.rich_ui import app_header, app_footer



def main_menu() -> None:
    # Main command loop for all CLI business actions.
    menu_items = [
        "Check-in a Member",
        "Add Member(s)",
        "Add/Update Session",
        "Add Facilitator/Instructor",
        "Print Report",
        "Exit",
    ]
    while True:
        clear_screen()
        rule("[bold]GYM BILLING SYSTEM[/]")
        console.print()
        menu_panel("Main Menu", menu_items, style="menu.bg")
        console.print()
        app_footer()

        choice = ask("Select an option (1-6)", default="").strip()
        if choice == "1":
            check_in_member()
        elif choice == "2":
            add_members()
        elif choice == "3":
            add_or_update_session()
        elif choice == "4":
            add_instructor()
        elif choice == "5":
            print_reports()
        elif choice == "6":
            console.print(Panel("[bold green]Thank you for using Gym On The Rock. Goodbye![/]", border_style="green", box=box.ROUNDED))
            app_footer()
            break
        else:
            error("Invalid selection. Please choose 1-6.")
        prompt_enter()
        app_footer()


def run() -> None:
    # Bootstrap shared data once before authentication and menu navigation.
    seed_default_data()
    clear_screen()
    # Show a vibrant welcome panel
    console.print(Panel(
        "[bold magenta]Welcome to[/] [bold green]Gym On The Rock[/] [bold magenta]Billing System[/] 🏋️\n\n"
        "[dim]Manage members, sessions, instructors, and reports.[/]",
        border_style="magenta",
        box=box.HEAVY,
        padding=(1, 2),
    ))
    app_footer()
    console.print()
    login()
    main_menu()


if __name__ == "__main__":
    run()
