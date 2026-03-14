from ..core.models import (
    sessions,
    instructors,
    generate_session_id,
    generate_instructor_id,
)
from ..ui import clear_screen, rule, panel, menu_panel, table_from_rows, ask, success, error, warning, console


def list_sessions() -> None:
    # Build a report-friendly view with instructor names resolved from IDs.
    if not sessions:
        console.print("[dim]No sessions available.[/]")
        return
    rows = []
    for sid, info in sessions.items():
        instructor_names = []
        for iid in info.get("instructors", []):
            instr = instructors.get(iid)
            if instr:
                instructor_names.append(f"{instr['first_name']} {instr['last_name']}")
            else:
                instructor_names.append(f"{iid} (unknown)")
        instructors_str = ", ".join(instructor_names) if instructor_names else "None assigned"
        rows.append((sid, info["name"], info["day"], info["time"], f"${info['cost']:.2f}", instructors_str))
    table_from_rows(
        ["ID", "Name", "Day(s)", "Time", "Cost", "Instructors"],
        rows,
        title="Sessions",
    )


def add_or_update_session() -> None:
    # Router for session admin actions from a single menu entry.
    clear_screen()
    rule("Add / Update Session")
    console.print()
    menu_panel("Session", ["Add Session", "Update Session"], style="menu.bg")
    console.print()
    choice = ask("Select an option (1-2 or 'exit' to leave)", default="").strip().lower()

    if choice == "exit":
        return
    elif choice == "1":
        add_session()
    elif choice == "2":
        update_session()
    else:
        error("Invalid option. Please enter 1, 2, or 'exit'.")


def _get_session_input():
    # Return a validated session payload, or None when the user cancels/exits.
    name = ask("Session name (type 'exit' to stop)", default="").strip()
    if name.lower() == "exit" or not name:
        return None
    day = ask("Day(s) session is held", default="").strip()
    if day.lower() == "exit" or not day:
        return None
    time = ask("Time (Morning/Evening/Both or 'exit' to stop)", default="").strip().title()
    if time.lower() == "exit" or time.lower() not in ["morning", "evening", "both"]:
        return None
    cost_str = ask("Cost per class (or 'exit' to stop)", default="").strip()
    if cost_str.lower() == "exit":
        return None
    try:
        cost = float(cost_str) if cost_str else 0.0
        if cost < 0:
            return None
    except ValueError:
        return None
    return {"name": name, "day": day, "time": time, "cost": cost}


def _get_instructor_ids():
    # Keep only instructor IDs that already exist in the registry.
    instructor_ids_raw = ask("Instructor IDs (comma separated) or leave blank", default="")
    if instructor_ids_raw is None:
        instructor_ids_raw = ""
    instructor_ids_raw = instructor_ids_raw.strip()
    instructor_ids = []
    if instructor_ids_raw:
        for iid in instructor_ids_raw.split(","):
            iid = iid.strip().upper()
            if iid in instructors:
                instructor_ids.append(iid)
            else:
                warning(f"Instructor ID {iid} does not exist and will be ignored.")
    return instructor_ids


def add_session() -> None:
    clear_screen()
    rule("Add Session")
    console.print()

    # Loop supports creating multiple sessions in one pass.
    while True:
        session_data = _get_session_input()
        if not session_data:
            break

        console.print()
        panel("[bold]Existing instructors:[/]", title="Instructors", style="panel.border")
        list_instructors()
        console.print()
        instructor_ids = _get_instructor_ids()

        session_id = generate_session_id()
        sessions[session_id] = {
            "name": session_data["name"],
            "day": session_data["day"],
            "time": session_data["time"],
            "cost": session_data["cost"],
            "instructors": instructor_ids,
        }
        success(f"Session added. Session ID: [bold]{session_id}[/] ")


def update_session() -> None:
    clear_screen()
    rule("Update Session")
    console.print()
    list_sessions()
    if not sessions:
        return
    console.print()

    sid = ask("Enter Session ID to update", default="").strip().upper()
    if sid not in sessions:
        error("Session not found.")
        return

    # Edit only provided fields; pressing Enter keeps existing values.
    info = sessions[sid]
    panel("Press Enter to keep existing value.", title="Edit Session", style="dim")
    console.print()

    name = ask(f"Session name [{info['name']}]", default=info["name"]).strip()
    if name:
        info["name"] = name
    day = ask(f"Day(s) [{info['day']}]", default=info["day"]).strip()
    if day:
        info["day"] = day
    time = ask(f"Time (Morning/Evening/Both) [{info['time']}]", default=info["time"]).strip()
    if time:
        info["time"] = time.title()

    cost_str = ask(f"Cost per class [{info['cost']}]", default=str(info["cost"])).strip()
    if cost_str:
        try:
            info["cost"] = float(cost_str)
        except ValueError:
            warning("Invalid cost. Keeping existing value.")

    console.print()
    console.print("[bold]Existing instructors:[/]")
    list_instructors()
    console.print()
    instructor_ids_raw = ask(
        "Instructor IDs (comma separated) to replace, or leave blank to keep",
        default="",
    ).strip()
    if instructor_ids_raw:
        instructor_ids = []
        for iid in instructor_ids_raw.split(","):
            iid = iid.strip().upper()
            if iid in instructors:
                instructor_ids.append(iid)
            else:
                warning(f"Instructor ID {iid} does not exist and will be ignored.")
        info["instructors"] = instructor_ids

    success("Session updated successfully.")


def list_instructors() -> None:
    if not instructors:
        console.print("[dim]No instructors available.[/]")
        return
    rows = [(iid, f"{info['first_name']} {info['last_name']}", info["contact"]) for iid, info in instructors.items()]
    table_from_rows(["ID", "Name", "Contact"], rows)


def add_instructor() -> None:
    clear_screen()
    rule("Add Facilitator / Instructor")
    console.print()
    panel("Enter instructor details. Type [bold]0[/] at first name to stop.", title="[bold]New Instructor[/]", style="cyan")
    console.print()

    # Loop allows quick entry of multiple instructors.
    while True:
        first_name = ask("First name (type 'exit' to stop)", default="").strip()
        if first_name.lower() == "exit":
            break
        last_name = ask("Last name (type 'exit' to stop)", default="").strip()
        if last_name.lower() == "exit":
            break
        contact = ask("Contact number (type 'exit' to stop)", default="").strip()
        if contact.lower() == "exit":
            break

        instructor_id = generate_instructor_id()
        instructors[instructor_id] = {
            "instructor_id": instructor_id,
            "first_name": first_name,
            "last_name": last_name,
            "contact": contact,
        }
        success(f"Instructor added. Instructor ID: [bold]{instructor_id}[/]")
        console.print()
