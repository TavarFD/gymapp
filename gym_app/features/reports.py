from rich.panel import Panel

from ..core.config import membership_types
from ..core.models import members, sessions
from ..ui import clear_screen, rule, panel, menu_panel, table_from_rows, ask, success, error, prompt_enter, console
from .sessions import list_sessions

NO_MEMBERS_MESSAGE = "[dim]No members in the system.[/]"
PANEL_BORDER_STYLE = "panel.border"

def print_reports() -> None:
    # Report hub: routes each menu choice to the corresponding report generator.
    menu_items = [
        "List all members and total number of members",
        "List all classes and their schedule",
        "Members by membership type and total monthly fees per type",
        "Members registered for each class and total earned per class",
        "Detailed report per client (monthly fee)",
        "Back to main menu",
    ]
    while True:
        clear_screen()
        rule("Reports 📊")
        console.print()
        menu_panel("Select a report", menu_items, style="menu.bg")
        console.print()
        from ..ui.rich_ui import app_footer
        app_footer()

        choice = ask("Select a report (1-6)", default="").strip()
        if choice == "1":
            report_all_members()
        elif choice == "2":
            report_all_classes()
        elif choice == "3":
            report_membership_summary()
        elif choice == "4":
            report_class_registrations()
        elif choice == "5":
            report_client_fees()
        elif choice == "6":
            break
        else:
            error("Invalid selection.")
        prompt_enter()
        app_footer()

def report_all_members() -> None:
    clear_screen()
    rule("All Members 🧑‍🤝‍🧑")
    console.print()
    if not members:
        console.print(NO_MEMBERS_MESSAGE)
        return
    rows = []
    for m in members.values():
        mem_type_info = membership_types[m["membership_type"]]
        mem_type = mem_type_info["name"]
        features = mem_type_info["features"]
        rows.append((m["member_id"], m["first_name"], m["last_name"], m["contact"], mem_type, features))
    table_from_rows(["Member ID", "First", "Last", "Contact", "Membership", "Features"], rows, title="Members")
    console.print()
    panel(f"[bold]Total members: {len(members)}[/]", title="Summary", style=PANEL_BORDER_STYLE)

def report_all_classes() -> None:
    clear_screen()
    rule("All Classes and Schedule 🗓️")
    console.print()
    list_sessions()

def report_membership_summary() -> None:
    clear_screen()
    rule("Membership Summary 🏅")
    console.print()
    if not members:
        console.print(NO_MEMBERS_MESSAGE)
        return

    rows = []
    # Aggregate counts and projected monthly revenue by membership tier.
    for key, info in membership_types.items():
        count = sum(1 for m in members.values() if m["membership_type"] == key)
        total_fees = count * info["monthly_fee"]
        rows.append((info["name"], count, f"${info['monthly_fee']:.2f}", f"${total_fees:.2f}"))
    table_from_rows(["Type", "Members", "Fee per member", "Total monthly fees"], rows, title="Summary")

def report_class_registrations() -> None:
    clear_screen()
    rule("Class Registrations and Earnings 💰")
    console.print()
    if not sessions:
        console.print("[dim]No sessions in the system.[/]")
        return

    for sid, sinfo in sessions.items():
        # Collect only members currently registered in this class.
        registered_members = [
            m for m in members.values() if sid in m.get("sessions_registered", [])
        ]
        panel_title = f"[bold]{sid} — {sinfo['name']}[/]"
        console.print(Panel(panel_title, border_style=PANEL_BORDER_STYLE))
        if not registered_members:
            console.print("  [dim]No members registered.[/]\n")
            continue

        rows = []
        total_earned = 0.0
        for m in registered_members:
            mem_type_key = m["membership_type"]
            discount = membership_types[mem_type_key]["discount"]
            fee_for_member = sinfo["cost"] * (1 - discount)
            total_earned += fee_for_member
            rows.append((
                m["member_id"],
                f"{m['first_name']} {m['last_name']}",
                membership_types[mem_type_key]["name"],
                f"${fee_for_member:.2f}",
            ))
        table_from_rows(["Member ID", "Name", "Membership", "Fee after discount"], rows)
        panel(f"  [bold]Total earned for this class: ${total_earned:.2f}[/]", title="Earnings", style=PANEL_BORDER_STYLE)

def report_client_fees() -> None:
    clear_screen()
    rule("Client Monthly Fees 💳")
    console.print()
    if not members:
        console.print(NO_MEMBERS_MESSAGE)
        return

    grand_total = 0.0
    # Per-client breakdown combines base membership fee and discounted class fees.
    for m in members.values():
        mem_type_key = m["membership_type"]
        mem_info = membership_types[mem_type_key]
        base_fee = mem_info["monthly_fee"]
        discount = mem_info["discount"]

        session_fees_total = 0.0
        lines = [
            f"[bold]Member:[/] {m['member_id']} — {m['first_name']} {m['last_name']}",
            f"  Membership: {mem_info['name']}  |  Base gym fee: ${base_fee:.2f}",
        ]
        if m.get("sessions_registered"):
            lines.append("  Classes registered:")
            for sid in m["sessions_registered"]:
                sinfo = sessions.get(sid)
                if not sinfo:
                    continue
                fee_after_discount = sinfo["cost"] * (1 - discount)
                session_fees_total += fee_after_discount
                lines.append(f"    {sid} {sinfo['name']} — ${sinfo['cost']:.2f} → ${fee_after_discount:.2f} (after discount)")
        else:
            lines.append("  No additional classes registered.")
        total_monthly_fee = base_fee + session_fees_total
        grand_total += total_monthly_fee
        lines.append(f"  [bold]Total monthly fee: ${total_monthly_fee:.2f}[/]")
        panel_content = "\n".join(lines)
        console.print(Panel(panel_content, title=f"[bold]{m['member_id']}[/]", border_style=PANEL_BORDER_STYLE))
        console.print()
    panel(f"[bold]Grand total monthly fees for all clients: ${grand_total:.2f}[/]", title="Grand Total", style=PANEL_BORDER_STYLE)
