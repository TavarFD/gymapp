import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from importlib import resources
from io import BytesIO
from pathlib import Path
import base64
import pkgutil
import sys

# Import your existing logic modules
from gym_app.core.models import seed_default_data, members, sessions, instructors
from gym_app.core.config import membership_types, PASSWORD
from gym_app.features.members import find_member, register_member_for_sessions
from gym_app.features.sessions import add_or_update_session, add_instructor
from gym_app.features.reports import (
    report_all_members, report_all_classes, report_membership_summary,
    report_class_registrations, report_client_fees
)

# --- GUI App ---
class GymApp(tk.Tk):
    # Tkinter front-end that operates on the same in-memory data used by CLI features.
    LOGO_FILE = "gymlogo.png"
    LABEL_FIRST_NAME = "First name"
    LABEL_LAST_NAME = "Last name"
    LABEL_CONTACT_NUMBER = "Contact number"
    LABEL_SESSION_NAME = "Session name"
    LABEL_INSTRUCTOR_IDS = "Instructor IDs (comma separated)"
    LABEL_DAYS = "Day(s)"
    NAME_PATTERN = r"^[A-Za-z\-\s]+$"
    EVENT_ENTER = "<Enter>"
    EVENT_LEAVE = "<Leave>"
    # ...existing code...
    def add_instructor_gui(self):
        self.clear_content()
        content = tk.Frame(self, bg="#181a1b")
        content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(content, text="Add Facilitator/Instructor", font=("Montserrat", 18, "bold"), bg="#181a1b", fg="#f9d423").pack(pady=10)
        fields = {}
        for label in [self.LABEL_FIRST_NAME, self.LABEL_LAST_NAME, self.LABEL_CONTACT_NUMBER]:
            tk.Label(content, text=label+":", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
            entry = tk.Entry(content, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
            entry.pack(pady=2, ipadx=8, ipady=6)
            fields[label] = entry
        msg_label = tk.Label(content, text="", font=("Montserrat", 11), bg="#181a1b", fg="#43cea2")
        msg_label.pack(pady=5)
        import re
        def add_instructor_action():
            first_name = fields[self.LABEL_FIRST_NAME].get().strip()
            last_name = fields[self.LABEL_LAST_NAME].get().strip()
            contact = fields["Contact number"].get().strip()
            phone_pattern = r"^\+?\d[\d\s\-]{7,}$"
            if not re.match(self.NAME_PATTERN, first_name):
                msg_label.config(text="First name invalid. Use only letters, spaces, or hyphens (e.g. 'John', 'Mary-Anne').", fg="#f9d423")
                return
            if not re.match(self.NAME_PATTERN, last_name):
                msg_label.config(text="Last name invalid. Use only letters, spaces, or hyphens (e.g. 'Doe', 'Smith-Jones').", fg="#f9d423")
                return
            if not re.match(phone_pattern, contact):
                msg_label.config(text="Phone invalid. Use digits, optional '+', spaces, dashes (e.g. '+1-876-555-1234', '8765551234').", fg="#f9d423")
                return
            from gym_app.core.models import instructors, generate_instructor_id
            instructor_id = generate_instructor_id()
            instructors[instructor_id] = {
                "instructor_id": instructor_id,
                "first_name": first_name,
                "last_name": last_name,
                "contact": contact,
            }
            msg_label.config(text=f"Instructor added. Instructor ID: {instructor_id}", fg="#43cea2")
            for entry in fields.values():
                entry.delete(0, tk.END)
        add_btn = tk.Button(content, text="Add Instructor", font=("Montserrat", 12, "bold"), bg="#f9d423", fg="#181a1b", command=add_instructor_action, relief=tk.FLAT, bd=0)
        add_btn.pack(pady=10, ipadx=10, ipady=6)
        add_btn.configure(cursor="hand2")
        add_btn.bind(self.EVENT_ENTER, lambda e: add_btn.config(bg="#43cea2", fg="#f9d423"))
        add_btn.bind(self.EVENT_LEAVE, lambda e: add_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn = tk.Button(content, text="Done", font=("Montserrat", 12), bg="#23272a", fg="#43cea2", command=self.create_menu, relief=tk.FLAT, bd=0)
        done_btn.pack(pady=2, ipadx=8, ipady=4)
        done_btn.configure(cursor="hand2")
        done_btn.bind(self.EVENT_ENTER, lambda e: done_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn.bind(self.EVENT_LEAVE, lambda e: done_btn.config(bg="#23272a", fg="#43cea2"))
        self.content_frame = content
    def __init__(self):
        super().__init__()
        self.title("Gym on the Rock Billing System")
        self.geometry("800x540")
        self.configure(bg="#181a1b")  # Jamaica black
        self.resizable(False, False)
        self.logged_in = False
        self.create_login()

    def _logo_search_roots(self):
        roots = [
            Path(__file__).resolve().parents[1],
            Path.cwd(),
            Path(sys.executable).resolve().parent,
        ]
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            roots.insert(0, Path(sys._MEIPASS))
        return roots

    def _load_logo_bytes(self):
        # Try package resources first, then filesystem fallbacks for frozen/bundled apps.
        # Most compatible loader across normal runs and many frozen loaders.
        data = pkgutil.get_data("gym_app.assets", self.LOGO_FILE)
        if data:
            return data

        # Preferred path: package resource (works in source runs).
        try:
            return resources.files("gym_app.assets").joinpath(self.LOGO_FILE).read_bytes()
        except Exception:
            pass

        # Fallback paths: helpful for PyInstaller and alternate launch dirs.
        for root in self._logo_search_roots():
            candidates = (
                root / "gym_app" / "assets" / self.LOGO_FILE,
                root / self.LOGO_FILE,
            )
            for candidate in candidates:
                if candidate.exists():
                    return candidate.read_bytes()

        raise FileNotFoundError(f"Could not find {self.LOGO_FILE} in package resources or known fallback paths")

    def _create_logo_image(self):
        logo_bytes = self._load_logo_bytes()
        target_width = 200

        # Preferred: Pillow for high-quality resize.
        try:
            from PIL import Image, ImageTk
            with Image.open(BytesIO(logo_bytes)) as pil_img:
                pil_img = pil_img.convert("RGB")
                base_width = 200
                w_percent = base_width / float(pil_img.size[0])
                h_size = int((float(pil_img.size[1]) * float(w_percent)))
                pil_img = pil_img.resize((base_width, h_size), Image.LANCZOS)
                return ImageTk.PhotoImage(pil_img)
        except Exception:
            pass

        # Fallback: Tk native PNG loader from base64 bytes (no Pillow needed).
        encoded = base64.b64encode(logo_bytes).decode("ascii")
        tk_img = tk.PhotoImage(data=encoded)
        if tk_img.width() > target_width:
            # PhotoImage.subsample uses integer factors; this keeps ratio while shrinking.
            factor = max(1, (tk_img.width() + target_width - 1) // target_width)
            tk_img = tk_img.subsample(factor, factor)
        return tk_img

    def create_login(self):
        # Initial screen; authentication gates access to the main management menu.
        self.clear_widgets()
        frame = tk.Frame(self, bg="#181a1b", bd=0, highlightthickness=0)
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        # --- Logo (packaged resource with filesystem fallback for frozen builds) ---
        try:
            self.logo_img = self._create_logo_image()
            logo_label = tk.Label(frame, image=self.logo_img, bg="#181a1b")
            logo_label.pack(pady=(18, 8))
        except Exception as e:
            import traceback
            print(f"[Logo] Failed to load packaged logo: {e}\n{traceback.format_exc()}")
            tk.Label(frame, text="[Logo missing]", font=("Montserrat", 14, "italic"), fg="#f9d423", bg="#181a1b").pack(pady=(18, 8))
        # --- Title and rest of login ---
        tk.Label(frame, text="GYM ON THE ROCK", font=("Montserrat", 26, "bold"), fg="#f9d423", bg="#181a1b").pack(pady=(0, 8))
        tk.Label(frame, text="Billing System", font=("Montserrat", 16, "bold"), fg="#43cea2", bg="#181a1b").pack(pady=(0, 12))
        tk.Label(frame, text="Password:", font=("Montserrat", 13), bg="#181a1b", fg="#fff").pack(pady=(0, 6))
        self.password_entry = tk.Entry(frame, show="*", font=("Montserrat", 13), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        self.password_entry.pack(pady=(0, 10), ipadx=8, ipady=6)
        login_btn = tk.Button(frame, text="Login", font=("Montserrat", 13, "bold"), bg="#f9d423", fg="#181a1b", command=self.check_login, relief=tk.FLAT, bd=0)
        login_btn.pack(pady=(8, 16), ipadx=18, ipady=6)
        login_btn.configure(cursor="hand2")
        login_btn.bind(self.EVENT_ENTER, lambda e: login_btn.config(bg="#43cea2", fg="#181a1b"))
        login_btn.bind(self.EVENT_LEAVE, lambda e: login_btn.config(bg="#f9d423", fg="#181a1b"))
        self.login_attempts = 3
        self.login_frame = frame

    def check_login(self):
        if self.password_entry.get() == PASSWORD:
            self.logged_in = True
            self.create_menu()
        else:
            self.login_attempts -= 1
            if self.login_attempts == 0:
                messagebox.showerror("Login Failed", "Too many failed attempts. System shutting down.")
                self.destroy()
            else:
                messagebox.showwarning("Login Failed", f"Incorrect password. {self.login_attempts} attempts left.")

    def create_menu(self):
        # Primary GUI navigation hub for member, session, instructor, and report workflows.
        self.clear_widgets()
        frame = tk.Frame(self, bg="#181a1b", bd=0, highlightthickness=0)
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(frame, text="Main Menu", font=("Montserrat", 22, "bold"), fg="#f9d423", bg="#181a1b").pack(pady=(18, 12))
        menu_items = [
            ("Check-in a Member", self.check_in_member_gui),
            ("Add Member(s)", self.add_members_gui),
            ("Add/Update Session", self.add_update_session_gui),
            ("Add Facilitator/Instructor", self.add_instructor_gui),
            ("Print Report", self.print_report_gui),
            ("Exit", self.destroy)
        ]
        for text, cmd in menu_items:
            btn = tk.Button(frame, text=text, font=("Montserrat", 15, "bold"), width=30, bg="#43cea2", fg="#181a1b", command=cmd, relief=tk.FLAT, bd=0, highlightthickness=2, highlightcolor="#f9d423")
            btn.pack(pady=7, ipadx=10, ipady=8)
            btn.configure(cursor="hand2")
            btn.bind(self.EVENT_ENTER, lambda e, b=btn: b.config(bg="#f9d423", fg="#181a1b"))
            btn.bind(self.EVENT_LEAVE, lambda e, b=btn: b.config(bg="#43cea2", fg="#181a1b"))
        self.menu_frame = frame

    def _show_session_registration(self, member):
        reg_win = tk.Toplevel(self)
        reg_win.title("Session Registration")
        reg_win.geometry("400x400")
        reg_win.configure(bg="#181a1b")
        tk.Label(reg_win, text="Register for Sessions", font=("Montserrat", 14, "bold"), bg="#181a1b", fg="#f9d423").pack(pady=10)
        session_ids = list(sessions.keys())
        session_vars = {}
        for sid in session_ids:
            sinfo = sessions[sid]
            var = tk.BooleanVar()
            tk.Checkbutton(reg_win, text=f"{sid}: {sinfo['name']} (${sinfo['cost']:.2f})", variable=var, font=("Montserrat", 12), bg="#181a1b", fg="#43cea2", selectcolor="#f9d423").pack(anchor=tk.W)
            session_vars[sid] = var
        def submit_sessions():
            selected = [sid for sid, var in session_vars.items() if var.get()]
            for sid in selected:
                if sid not in member["sessions_registered"]:
                    member["sessions_registered"].append(sid)
            tk.messagebox.showinfo("Registration", f"Registered for sessions: {', '.join(selected)}")
            reg_win.destroy()
        submit_btn = tk.Button(reg_win, text="Submit", font=("Montserrat", 12, "bold"), bg="#f9d423", fg="#181a1b", command=submit_sessions, relief=tk.FLAT, bd=0)
        submit_btn.pack(pady=10, ipadx=10, ipady=6)
        submit_btn.configure(cursor="hand2")
        submit_btn.bind(self.EVENT_ENTER, lambda e: submit_btn.config(bg="#43cea2", fg="#f9d423"))
        submit_btn.bind(self.EVENT_LEAVE, lambda e: submit_btn.config(bg="#f9d423", fg="#181a1b"))

    def check_in_member_gui(self):
        self.clear_content()
        content = tk.Frame(self, bg="#181a1b")
        content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(content, text="Check-in Member", font=("Montserrat", 18, "bold"), bg="#181a1b", fg="#f9d423").pack(pady=10)
        tk.Label(content, text="Enter membership number:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        member_id_entry = tk.Entry(content, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        member_id_entry.pack(pady=2, ipadx=8, ipady=6)
        msg_label = tk.Label(content, text="", font=("Montserrat", 11), bg="#181a1b", fg="#43cea2")
        msg_label.pack(pady=5)
        def check_in_action():
            member_id = member_id_entry.get().strip().upper()
            member = find_member(member_id)
            if not member:
                msg_label.config(text="Member not found. Please add the member first.", fg="#f9d423")
                return
            import datetime
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            member.setdefault("checkins", []).append(now)
            msg_label.config(text=f"Welcome {member['first_name']} {member['last_name']}! Check-in recorded at {now}", fg="#43cea2")
            if tk.messagebox.askyesno("Register", "Register this member for sessions for the next 30 days?"):
                self._show_session_registration(member)
        checkin_btn = tk.Button(content, text="Check In", font=("Montserrat", 12, "bold"), bg="#f9d423", fg="#181a1b", command=check_in_action, relief=tk.FLAT, bd=0)
        checkin_btn.pack(pady=10, ipadx=10, ipady=6)
        checkin_btn.configure(cursor="hand2")
        checkin_btn.bind(self.EVENT_ENTER, lambda e: checkin_btn.config(bg="#43cea2", fg="#f9d423"))
        checkin_btn.bind(self.EVENT_LEAVE, lambda e: checkin_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn = tk.Button(content, text="Done", font=("Montserrat", 12), bg="#23272a", fg="#43cea2", command=self.create_menu, relief=tk.FLAT, bd=0)
        done_btn.pack(pady=2, ipadx=8, ipady=4)
        done_btn.configure(cursor="hand2")
        done_btn.bind(self.EVENT_ENTER, lambda e: done_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn.bind(self.EVENT_LEAVE, lambda e: done_btn.config(bg="#23272a", fg="#43cea2"))
        self.content_frame = content

    def add_members_gui(self):
        self.clear_content()
        content = tk.Frame(self, bg="#181a1b")
        content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(content, text="Add Member(s)", font=("Montserrat", 18, "bold"), bg="#181a1b", fg="#f9d423").pack(pady=10)
        fields = {}
        for label in [self.LABEL_FIRST_NAME, self.LABEL_LAST_NAME, self.LABEL_CONTACT_NUMBER]:
            tk.Label(content, text=label+":", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
            entry = tk.Entry(content, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
            entry.pack(pady=2, ipadx=8, ipady=6)
            fields[label] = entry
        tk.Label(content, text="Membership type:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        mem_types = list(membership_types.keys())
        mem_type_var = tk.StringVar(value=mem_types[0])
        mem_type_menu = tk.OptionMenu(content, mem_type_var, *mem_types)
        mem_type_menu.config(font=("Montserrat", 12), bg="#23272a", fg="#f9d423", highlightthickness=1, highlightcolor="#43cea2")
        mem_type_menu.pack(pady=2)
        features_frame = tk.Frame(content, bg="#181a1b")
        features_frame.pack(pady=5)
        for key in mem_types:
            info = membership_types[key]
            tk.Label(features_frame, text=f"{info['name']}: {info['features']} (${info['monthly_fee']:.2f}/mo)", font=("Montserrat", 11), bg="#181a1b", fg="#f9d423").pack(anchor=tk.W)
        msg_label = tk.Label(content, text="", font=("Montserrat", 11), bg="#181a1b", fg="#43cea2")
        msg_label.pack(pady=5)
        import re
        def add_member_action():
            first_name = fields[self.LABEL_FIRST_NAME].get().strip()
            last_name = fields[self.LABEL_LAST_NAME].get().strip()
            contact = fields[self.LABEL_CONTACT_NUMBER].get().strip()
            mem_type = mem_type_var.get()
            phone_pattern = r"^\+?\d[\d\s\-]{7,}$"
            if not re.match(self.NAME_PATTERN, first_name):
                msg_label.config(text="First name invalid. Use only letters, spaces, or hyphens (e.g. 'John', 'Mary-Anne').", fg="#f9d423")
                return
            if not re.match(self.NAME_PATTERN, last_name):
                msg_label.config(text="Last name invalid. Use only letters, spaces, or hyphens (e.g. 'Doe', 'Smith-Jones').", fg="#f9d423")
                return
            if not re.match(phone_pattern, contact):
                msg_label.config(text="Phone invalid. Use digits, optional '+', spaces, dashes (e.g. '+1-876-555-1234', '8765551234').", fg="#f9d423")
                return
            if mem_type not in membership_types:
                msg_label.config(text="Invalid membership type. Member not added.", fg="#f9d423")
                return
            from gym_app.core.models import generate_member_id
            member_id = generate_member_id()
            members[member_id] = {
                "member_id": member_id,
                "first_name": first_name,
                "last_name": last_name,
                "contact": contact,
                "membership_type": mem_type,
                "sessions_registered": [],
                "checkins": [],
            }
            msg_label.config(text=f"Member added. Membership number: {member_id}", fg="#43cea2")
            for entry in fields.values():
                entry.delete(0, tk.END)
        add_btn = tk.Button(content, text="Add Member", font=("Montserrat", 12, "bold"), bg="#f9d423", fg="#181a1b", command=add_member_action, relief=tk.FLAT, bd=0)
        add_btn.pack(pady=10, ipadx=10, ipady=6)
        add_btn.configure(cursor="hand2")
        add_btn.bind(self.EVENT_ENTER, lambda e: add_btn.config(bg="#43cea2", fg="#f9d423"))
        add_btn.bind(self.EVENT_LEAVE, lambda e: add_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn = tk.Button(content, text="Done", font=("Montserrat", 12), bg="#23272a", fg="#43cea2", command=self.create_menu, relief=tk.FLAT, bd=0)
        done_btn.pack(pady=2, ipadx=8, ipady=4)
        done_btn.configure(cursor="hand2")
        done_btn.bind(self.EVENT_ENTER, lambda e: done_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn.bind(self.EVENT_LEAVE, lambda e: done_btn.config(bg="#23272a", fg="#43cea2"))
        self.content_frame = content

    def clear_content(self):
        # Remove only the content frame, not the menu or login
        if hasattr(self, 'content_frame') and self.content_frame:
            self.content_frame.destroy()
            self.content_frame = None

    def _validate_session_name(self, name, msg_label):
        import re
        name_pattern = r"^[A-Za-z\-\s]+$"
        if not re.match(name_pattern, name):
            msg_label.config(text="Session name invalid. Use only letters, spaces, or hyphens (e.g. 'Yoga', 'Spin Class').", fg="#f9d423")
            return False
        return True

    def _validate_and_parse_days(self, day_str, msg_label):
        import re
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        day_pattern = r"^([A-Za-z]+)(,\s*[A-Za-z]+)*$"
        if not re.match(day_pattern, day_str):
            msg_label.config(text=f"{self.LABEL_DAYS} invalid. Use days separated by commas (e.g. 'Monday', 'Mon, Wed').", fg="#f9d423")
            return None
        day_list = [d.strip().capitalize() for d in day_str.split(",")]
        for d in day_list:
            if d not in day_names:
                msg_label.config(text=f"Day '{d}' invalid. Use full day names (e.g. 'Monday', 'Tuesday').", fg="#f9d423")
                return None
        return day_list

    def _validate_time(self, time_str, msg_label):
        if time_str not in ["Morning", "Evening", "Both"]:
            msg_label.config(text="Time invalid. Choose 'Morning', 'Evening', or 'Both'.", fg="#f9d423")
            return False
        return True

    def _validate_and_parse_cost(self, cost_str, msg_label):
        import re
        cost_pattern = r"^\d+(\.\d{1,2})?$"
        if not re.match(cost_pattern, cost_str):
            msg_label.config(text="Cost invalid. Use numbers (e.g. '100', '99.99').", fg="#f9d423")
            return None
        try:
            return float(cost_str)
        except ValueError:
            msg_label.config(text="Cost invalid. Use numbers (e.g. '100', '99.99').", fg="#f9d423")
            return None

    def _validate_and_parse_instructors(self, instructor_ids_raw, msg_label):
        import re
        from gym_app.core.models import instructors
        instructor_pattern = r"^([A-Z0-9]+)(,\s*[A-Z0-9]+)*$"
        if instructor_ids_raw and not re.match(instructor_pattern, instructor_ids_raw.replace(' ', '')):
            msg_label.config(text="Instructor IDs invalid. Use comma-separated uppercase IDs (e.g. 'A1,B2,C3').", fg="#f9d423")
            return None
        return [iid.strip().upper() for iid in instructor_ids_raw.split(",") if iid.strip().upper() in instructors] if instructor_ids_raw else []

    def _add_session(self, fields, msg_label):
        from gym_app.core.models import sessions, generate_session_id
        name = fields[self.LABEL_SESSION_NAME].get().strip()
        day_str = fields[self.LABEL_DAYS].get().strip()
        time = fields["Time"].get()
        cost_str = fields["Cost"].get().strip()
        instructor_ids_raw = fields[self.LABEL_INSTRUCTOR_IDS].get().strip()

        if not self._validate_session_name(name, msg_label):
            return
        day_list = self._validate_and_parse_days(day_str, msg_label)
        if day_list is None:
            return
        if not self._validate_time(time, msg_label):
            return
        cost_val = self._validate_and_parse_cost(cost_str, msg_label)
        if cost_val is None:
            return
        instructor_ids = self._validate_and_parse_instructors(instructor_ids_raw, msg_label)
        if instructor_ids is None:
            return

        session_id = generate_session_id()
        sessions[session_id] = {
            "name": name,
            "day": ", ".join(day_list),
            "time": time,
            "cost": cost_val,
            "instructors": instructor_ids,
        }
        msg_label.config(text=f"Session added. Session ID: {session_id}", fg="#43cea2")
        for entry in fields.values():
            if isinstance(entry, tk.Entry):
                entry.delete(0, tk.END)

    def _update_field_name(self, info, field_value, msg_label):
        """Update session name field."""
        if not self._validate_session_name(field_value, msg_label):
            return False
        info["name"] = field_value
        return True

    def _update_field_day(self, info, field_value, msg_label):
        """Update session day field."""
        day_list = self._validate_and_parse_days(field_value, msg_label)
        if day_list is None:
            return False
        info["day"] = ", ".join(day_list)
        return True

    def _update_field_time(self, info, field_value, msg_label):
        """Update session time field."""
        if not self._validate_time(field_value, msg_label):
            return False
        info["time"] = field_value
        return True

    def _update_field_cost(self, info, field_value, msg_label):
        """Update session cost field."""
        cost_val = self._validate_and_parse_cost(field_value, msg_label)
        if cost_val is None:
            return False
        info["cost"] = cost_val
        return True

    def _update_field_instructors(self, info, field_value, msg_label):
        """Update session instructors field."""
        instructor_ids = self._validate_and_parse_instructors(field_value, msg_label)
        if instructor_ids is None:
            return False
        info["instructors"] = instructor_ids
        return True

    def _update_session_field(self, info, field_name, field_value, msg_label):
        """Update a single session field with validation."""
        field_handlers = {
            "name": self._update_field_name,
            "day": self._update_field_day,
            "time": self._update_field_time,
            "cost": self._update_field_cost,
            "instructors": self._update_field_instructors,
        }
        if field_name in field_handlers and field_value:
            return field_handlers[field_name](info, field_value, msg_label)
        return True

    def _update_session(self, fields, msg_label):
        from gym_app.core.models import sessions
        sid = getattr(self, '_update_sid', None)
        if not sid or sid not in sessions:
            msg_label.config(text="Session not found. Please enter a valid Session ID.", fr="#f9d423")
            return
        info = sessions[sid]
        name = fields["Session name"].get().strip()
        day_str = fields[self.LABEL_DAYS].get().strip()
        time = fields["Time"].get()
        cost_str = fields["Cost"].get().strip()
        instructor_ids_raw = fields[self.LABEL_INSTRUCTOR_IDS].get().strip()

        if not self._update_session_field(info, "name", name, msg_label):
            return
        if not self._update_session_field(info, "day", day_str, msg_label):
            return
        if not self._update_session_field(info, "time", time, msg_label):
            return
        if not self._update_session_field(info, "cost", cost_str, msg_label):
            return
        if not self._update_session_field(info, "instructors", instructor_ids_raw, msg_label):
            return
        msg_label.config(text="Session updated successfully.", fg="#43cea2")

    def _show_add_session_fields(self, content, fields):
        """Show fields for adding a new session."""
        edit_frame = self._create_session_edit_frame(content, fields)
        return edit_frame

    def _show_update_session_prompt(self, content):
        """Show prompt to enter session ID for updating."""
        prompt_frame = tk.Frame(content, bg="#181a1b")
        prompt_frame.pack()
        tk.Label(prompt_frame, text="Enter Session ID to update:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        sid_entry = tk.Entry(prompt_frame, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        sid_entry.pack(pady=2, ipadx=8, ipady=6)
        return prompt_frame, sid_entry

    def _create_session_edit_frame(self, parent, fields):
        """Create and populate the session edit frame."""
        if hasattr(self, '_edit_frame') and self._edit_frame:
            self._edit_frame.destroy()
        edit_frame = tk.Frame(parent, bg="#181a1b")
        edit_frame.pack()
        self._edit_frame = edit_frame
        
        self._add_session_name_field(edit_frame, fields)
        self._add_session_days_field(edit_frame, fields)
        self._add_session_time_field(edit_frame, fields)
        self._add_session_cost_field(edit_frame, fields)
        self._add_session_instructors_field(edit_frame, fields)
        return edit_frame

    def _add_session_name_field(self, parent, fields):
        """Add session name field."""
        tk.Label(parent, text=self.LABEL_SESSION_NAME+":", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        fields[self.LABEL_SESSION_NAME] = tk.Entry(parent, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        fields[self.LABEL_SESSION_NAME].pack(pady=2, ipadx=8, ipady=6)

    def _add_session_days_field(self, parent, fields):
        """Add session days field."""
        tk.Label(parent, text=f"{self.LABEL_DAYS}:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        fields[self.LABEL_DAYS] = tk.Entry(parent, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        fields[self.LABEL_DAYS].pack(pady=2, ipadx=8, ipady=6)

    def _add_session_time_field(self, parent, fields):
        """Add session time field."""
        tk.Label(parent, text="Time:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        time_options = ["Morning", "Evening", "Both"]
        time_var = tk.StringVar(value=time_options[0])
        fields["Time"] = time_var
        time_menu = tk.OptionMenu(parent, time_var, *time_options)
        time_menu.config(font=("Montserrat", 12), bg="#23272a", fg="#f9d423", highlightthickness=1, highlightcolor="#43cea2")
        time_menu.pack(pady=2)

    def _add_session_cost_field(self, parent, fields):
        """Add session cost field."""
        tk.Label(parent, text="Cost:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        fields["Cost"] = tk.Entry(parent, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        fields["Cost"].pack(pady=2, ipadx=8, ipady=6)

    def _add_session_instructors_field(self, parent, fields):
        """Add session instructors field."""
        tk.Label(parent, text=self.LABEL_INSTRUCTOR_IDS+":", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        fields[self.LABEL_INSTRUCTOR_IDS] = tk.Entry(parent, font=("Montserrat", 12), bg="#23272a", fg="#f9d423", relief=tk.FLAT, highlightthickness=1, highlightcolor="#43cea2")
        fields[self.LABEL_INSTRUCTOR_IDS].pack(pady=2, ipadx=8, ipady=6)

    def _populate_session_field_values(self, session_id, fields):
        """Populate session fields with existing values."""
        from gym_app.core.models import sessions
        info = sessions[session_id]
        fields[self.LABEL_SESSION_NAME].insert(0, info["name"])
        fields[self.LABEL_DAYS].insert(0, info["day"])
        fields["Time"].set(info["time"])
        fields["Cost"].insert(0, str(info["cost"]))
        fields[self.LABEL_INSTRUCTOR_IDS].insert(0, ", ".join(info["instructors"]))

    def _show_session_buttons(self, parent, option_var, fields, msg_label):
        """Show submit and done buttons for session form."""
        def handle_session_action():
            choice = option_var.get()
            if choice == "1":
                self._add_session(fields, msg_label)
            elif choice == "2":
                self._update_session(fields, msg_label)
            else:
                msg_label.config(text="Invalid selection.", fg="#f9d423")

        submit_btn = tk.Button(parent, text="Submit", font=("Montserrat", 12, "bold"), bg="#f9d423", fg="#181a1b", command=handle_session_action, relief=tk.FLAT, bd=0)
        submit_btn.pack(pady=10, ipadx=10, ipady=6)
        submit_btn.configure(cursor="hand2")
        submit_btn.bind(self.EVENT_ENTER, lambda e: submit_btn.config(bg="#43cea2", fg="#f9d423"))
        submit_btn.bind(self.EVENT_LEAVE, lambda e: submit_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn = tk.Button(parent, text="Done", font=("Montserrat", 12), bg="#23272a", fg="#43cea2", command=self.create_menu, relief=tk.FLAT, bd=0)
        done_btn.pack(pady=2, ipadx=8, ipady=4)
        done_btn.configure(cursor="hand2")
        done_btn.bind("<Enter>", lambda e: done_btn.config(bg="#f9d423", fg="#181a1b"))
        done_btn.bind("<Leave>", lambda e: done_btn.config(bg="#23272a", fg="#43cea2"))

    def add_update_session_gui(self):
        # Single form supports both creating new sessions and editing existing ones.
        self.clear_content()
        content = tk.Frame(self, bg="#181a1b")
        content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        tk.Label(content, text="Add / Update Session", font=("Montserrat", 18, "bold"), bg="#181a1b", fg="#f9d423").pack(pady=10)
        option_var = tk.StringVar(value="1")
        tk.Label(content, text="Select an option:", font=("Montserrat", 12), bg="#181a1b", fg="#43cea2").pack()
        tk.Radiobutton(content, text="Add Session", variable=option_var, value="1", font=("Montserrat", 12), bg="#181a1b", fg="#f9d423", selectcolor="#43cea2").pack(anchor=tk.W)
        tk.Radiobutton(content, text="Update Session", variable=option_var, value="2", font=("Montserrat", 12), bg="#181a1b", fg="#f9d423", selectcolor="#43cea2").pack(anchor=tk.W)
        msg_label = tk.Label(content, text="", font=("Montserrat", 11), bg="#181a1b", fg="#43cea2")
        msg_label.pack(pady=5)
        fields = {}

        def on_option_change(*_):
            if hasattr(self, '_edit_frame') and self._edit_frame:
                self._edit_frame.destroy()
            if option_var.get() == "1":
                edit_frame = self._create_session_edit_frame(content, fields)
                self._show_session_buttons(edit_frame, option_var, fields, msg_label)
                self._update_sid = None
            else:
                prompt_frame, sid_entry = self._show_update_session_prompt(content)
                def load_session():
                    sid = sid_entry.get().strip().upper()
                    from gym_app.core.models import sessions
                    if sid not in sessions:
                        msg_label.config(text="Session ID not found.", fg="#f9d423")
                        return
                    self._update_sid = sid
                    prompt_frame.destroy()
                    edit_frame = self._create_session_edit_frame(content, fields)
                    self._populate_session_field_values(sid, fields)
                    self._show_session_buttons(edit_frame, option_var, fields, msg_label)
                load_btn = tk.Button(prompt_frame, text="Load", font=("Montserrat", 12, "bold"), bg="#f9d423", fg="#181a1b", command=load_session, relief=tk.FLAT, bd=0)
                load_btn.pack(pady=10, ipadx=10, ipady=6)
                load_btn.configure(cursor="hand2")
                load_btn.bind(self.EVENT_ENTER, lambda e: load_btn.config(bg="#43cea2", fg="#f9d423"))
                load_btn.bind(self.EVENT_LEAVE, lambda e: load_btn.config(bg="#f9d423", fg="#181a1b"))

        option_var.trace_add('write', on_option_change)
        on_option_change()
        self.content_frame = content

    def _populate_tree(self, tree, columns):
        """Helper to set tree column headings."""
        for c in columns:
            tree.heading(c, text=c)

    def _add_all_members_report(self, tab):
        """Add all members report tab."""
        frame = tk.Frame(tab, bg="#181a1b")
        tab.add(frame, text="All Members")
        cols = ("ID", "First", "Last", "Contact", "Type", "Features")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        self._populate_tree(tree, cols)
        for m in members.values():
            mem_type_info = membership_types[m["membership_type"]]
            tree.insert("", "end", values=(m["member_id"], m["first_name"], m["last_name"], m["contact"], mem_type_info["name"], mem_type_info["features"]))
        tree.pack(fill=tk.BOTH, expand=True)

    def _add_classes_report(self, tab):
        """Add classes and schedule report tab."""
        frame = tk.Frame(tab, bg="#181a1b")
        tab.add(frame, text="Classes & Schedule")
        cols = ("Session ID", "Name", "Day(s)", "Time", "Cost", "Instructors")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        self._populate_tree(tree, cols)
        for sid, sinfo in sessions.items():
            instr_names = ", ".join([f'{instructors[iid]["first_name"]} {instructors[iid]["last_name"]}' for iid in sinfo.get("instructors", []) if iid in instructors])
            tree.insert("", "end", values=(sid, sinfo["name"], sinfo["day"], sinfo["time"], f"${sinfo['cost']:.2f}", instr_names))
        tree.pack(fill=tk.BOTH, expand=True)

    def _add_membership_summary_report(self, tab):
        """Add membership summary report tab."""
        frame = tk.Frame(tab, bg="#181a1b")
        tab.add(frame, text="Membership Summary")
        cols = ("Type", "Members", "Fee per member", "Total monthly fees")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        self._populate_tree(tree, cols)
        for key, info in membership_types.items():
            count = sum(1 for m in members.values() if m["membership_type"] == key)
            total_fees = count * info["monthly_fee"]
            tree.insert("", "end", values=(info["name"], count, f"${info['monthly_fee']:.2f}", f"${total_fees:.2f}"))
        tree.pack(fill=tk.BOTH, expand=True)

    def _add_class_registrations_report(self, tab):
        """Add class registrations and earnings report tab."""
        frame = tk.Frame(tab, bg="#181a1b")
        tab.add(frame, text="Class Registrations & Earnings")
        cols = ("Session ID", "Class Name", "Member ID", "Name", "Membership", "Fee after discount")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        self._populate_tree(tree, cols)
        for sid, sinfo in sessions.items():
            for m in members.values():
                if sid in m.get("sessions_registered", []):
                    mem_type_key = m["membership_type"]
                    discount = membership_types[mem_type_key]["discount"]
                    fee_for_member = sinfo["cost"] * (1 - discount)
                    tree.insert("", "end", values=(sid, sinfo["name"], m["member_id"], f'{m["first_name"]} {m["last_name"]}', membership_types[mem_type_key]["name"], f"${fee_for_member:.2f}"))
        tree.pack(fill=tk.BOTH, expand=True)

    def _add_client_fees_report(self, tab):
        """Add client monthly fees report tab."""
        frame = tk.Frame(tab, bg="#181a1b")
        tab.add(frame, text="Client Monthly Fees")
        cols = ("Member ID", "Name", "Membership", "Base Fee", "Classes Registered", "Class Fees", "Total Monthly Fee")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        self._populate_tree(tree, cols)
        for m in members.values():
            mem_type_key = m["membership_type"]
            mem_info = membership_types[mem_type_key]
            base_fee = mem_info["monthly_fee"]
            discount = mem_info["discount"]
            session_fees_total = 0.0
            class_list = []
            for sid in m.get("sessions_registered", []):
                sinfo = sessions.get(sid)
                if sinfo:
                    fee_after_discount = sinfo["cost"] * (1 - discount)
                    session_fees_total += fee_after_discount
                    class_list.append(f'{sid} {sinfo["name"]}')
            total_monthly_fee = base_fee + session_fees_total
            tree.insert("", "end", values=(m["member_id"], f'{m["first_name"]} {m["last_name"]}', mem_info["name"], f"${base_fee:.2f}", ", ".join(class_list) if class_list else "None", f"${session_fees_total:.2f}", f"${total_monthly_fee:.2f}"))
        tree.pack(fill=tk.BOTH, expand=True)

    def print_report_gui(self):
        # Reports are presented as tabbed views so each report type is isolated and readable.
        win = tk.Toplevel(self)
        win.title("Reports")
        win.geometry("900x600")
        win.configure(bg="#181a1b")
        tab = ttk.Notebook(win)
        tab.pack(fill=tk.BOTH, expand=True)
        self._add_all_members_report(tab)
        self._add_classes_report(tab)
        self._add_membership_summary_report(tab)
        self._add_class_registrations_report(tab)
        self._add_client_fees_report(tab)

    def clear_widgets(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    seed_default_data()
    app = GymApp()
    app.mainloop()
