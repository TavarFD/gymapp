from datetime import datetime

from ..core.config import membership_types
from ..core.models import members, sessions, generate_member_id
from ..ui import clear_screen, rule, panel, ask, success, error, warning, console
from .sessions import list_sessions


def find_member(member_id: str):
    # IDs are normalized to uppercase so lookups stay consistent.
    return members.get(member_id.upper())


def check_in_member() -> None:
    clear_screen()
    rule("Check-in Member 🏃")
    console.print()

    member_id = ask("Enter membership number", default="").strip().upper()

    member = find_member(member_id)
    if not member:
        error("Member not found. Please add the member first.")
        return

    now = datetime.now()
    visit_record = now.strftime("%Y-%m-%d %H:%M:%S")
    # Persist each check-in as a timestamp to support attendance history.
    member.setdefault("checkins", []).append(visit_record)
    success(f"Welcome {member['first_name']} {member['last_name']}! 🎉")
    console.print(f"  [muted]Check-in recorded at {visit_record}[/]")
    console.print()

    panel("[bold]Classes currently offered:[/]", title="Available Classes", style="menu.bg")
    list_sessions()
    console.print()

    choice = ask("Register this member for sessions for the next 30 days? (Y/N)", default="N").strip().upper()
    if choice == "Y":
        register_member_for_sessions(member_id)
    from ..ui.rich_ui import app_footer
    app_footer()


def register_member_for_sessions(member_id: str) -> None:
    member = members[member_id]
    member.setdefault("sessions_registered", [])

    # Repeatedly accept session IDs until the user enters 0.
    while True:
        session_id = ask("Enter Session ID to register (or 0 to stop)", default="").strip().upper()
        if session_id == "0":
            break
        if session_id not in sessions:
            error("Invalid Session ID. Please try again.")
            continue
        if session_id in member["sessions_registered"]:
            warning("Member already registered for this session.")
            continue
        member["sessions_registered"].append(session_id)
        success("Session registered successfully.")


def add_members() -> None:
    # Batch entry loop lets staff add multiple members in one visit.
    while True:
        first_name = ask("First name (or 'exit' to stop)", default="").strip()
        if first_name.lower() == "exit":
            break
        if not first_name.isalpha():
            error("First name must be alphabetic.")
            continue
        last_name = ask("Last name", default="").strip()
        if not last_name.isalpha():
            error("Last name must be alphabetic.")
            continue
        contact = ask("Contact number", default="").strip()
        if not contact.isdigit() or len(contact) < 7:
            error("Contact number must be numeric and at least 7 digits.")
            continue

        console.print()
        panel("[bold]Membership types:[/]", title="Types", style="panel.border")
        for key, info in membership_types.items():
            console.print(
                f"  [bold magenta]{info['name']}:[/] [bold yellow]${info['monthly_fee']:.2f}[/]/mo, "
                f"[bold cyan]{int(info['discount'] * 100)}%[/] session discount, "
                f"[bold green]{info['free_sessions']}[/] free PT session(s)\n    Features: {info['features']}"
            )
        console.print()

        mem_type_input = ask("Membership type (Platinum/Diamond/Gold/Standard)", default="").strip().upper()
        if mem_type_input not in membership_types:
            error("Invalid membership type. Member not added.")
            continue

        member_id = generate_member_id()
        members[member_id] = {
            "member_id": member_id,
            "first_name": first_name,
            "last_name": last_name,
            "contact": contact,
            "membership_type": mem_type_input,
            "sessions_registered": [],
            "checkins": [],
        }
        success(f"Member added. Membership number: [bold]{member_id}[/] 🎫")
        console.print()
    from ..ui.rich_ui import app_footer
    app_footer()
