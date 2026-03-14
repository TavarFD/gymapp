# Central in-memory stores shared by both CLI and GUI flows.
members: dict = {}
sessions: dict = {}
instructors: dict = {}

# Simple counters used to generate readable IDs like M1001, S201, I301.
_member_id_counter: int = 1000
_session_id_counter: int = 200
_instructor_id_counter: int = 300


def generate_member_id() -> str:
    global _member_id_counter
    _member_id_counter += 1
    return f"M{_member_id_counter}"


def generate_session_id() -> str:
    global _session_id_counter
    _session_id_counter += 1
    return f"S{_session_id_counter}"


def generate_instructor_id() -> str:
    global _instructor_id_counter
    _instructor_id_counter += 1
    return f"I{_instructor_id_counter}"


def seed_default_data() -> None:
    """Seed the system with the default Spinning and Martial Arts sessions."""
    # Ensure the app starts with baseline sessions so reports and registration are usable immediately.
    spinning_id = generate_session_id()
    martial_id = generate_session_id()

    sessions[spinning_id] = {
        "name": "Spinning",
        "day": "Monday, Wednesday, Friday",
        "time": "Evening",
        "cost": 900.0,
        "instructors": [],
    }
    sessions[martial_id] = {
        "name": "Martial Arts",
        "day": "Tuesday, Thursday",
        "time": "Evening",
        "cost": 1100.0,
        "instructors": [],
    }

