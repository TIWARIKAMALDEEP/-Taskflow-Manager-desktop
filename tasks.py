# ============================================================
# tasks.py — Task business-logic layer
# ============================================================
from datetime import datetime, timedelta
import db


def add_task(user_id, title, description, deadline_str, priority):
    title = title.strip()
    if not title:
        return False, "Title cannot be empty."
    deadline = _parse_deadline(deadline_str)
    try:
        tid = db.insert_task(user_id, title, description, deadline, priority)
        return True, tid
    except Exception as e:
        return False, str(e)


def edit_task(task_id, title, description, deadline_str, priority, status):
    title = title.strip()
    if not title:
        return False, "Title cannot be empty."
    deadline = _parse_deadline(deadline_str)
    try:
        db.update_task(task_id, title, description, deadline, priority, status)
        return True, "Task updated."
    except Exception as e:
        return False, str(e)


def remove_task(task_id):
    try:
        db.delete_task(task_id)
        return True, "Task deleted."
    except Exception as e:
        return False, str(e)


def toggle_status(task_id, current_status):
    new = "Completed" if current_status == "Pending" else "Pending"
    try:
        db.toggle_task_status(task_id, new)
        return True, new
    except Exception as e:
        return False, str(e)


def get_tasks(user_id, status_filter=None, search=None, sort_by="deadline"):
    return db.fetch_tasks(user_id, status_filter, search, sort_by)


def get_stats(user_id):
    counts = db.get_task_counts(user_id)
    return {
        "total":     int(counts["total"]     or 0),
        "completed": int(counts["completed"] or 0),
        "pending":   int(counts["pending"]   or 0),
        "overdue":   int(counts["overdue"]   or 0),
    }


def get_upcoming(user_id, hours=24):
    """Return pending tasks whose deadline is within `hours` hours."""
    tasks = db.fetch_tasks(user_id, status_filter="Pending")
    now   = datetime.now()
    cutoff = now + timedelta(hours=hours)
    upcoming = []
    for t in tasks:
        if t["deadline"] and now <= t["deadline"] <= cutoff:
            upcoming.append(t)
    return upcoming


def export_csv(user_id, filepath):
    return db.export_tasks_to_csv(user_id, filepath)


# ── Internal helpers ─────────────────────────────────────────
def _parse_deadline(s: str):
    if not s or not s.strip():
        return None
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d", "%d/%m/%Y %H:%M",
                "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s.strip(), fmt)
        except ValueError:
            continue
    return None


def is_overdue(task) -> bool:
    if task["status"] == "Completed":
        return False
    if task["deadline"] and task["deadline"] < datetime.now():
        return True
    return False