# ============================================================
# main.py — TaskFlow|  CustomTkinter desktop app
# ============================================================
import db
print("DB FILE PATH:", db.__file__)
print("DB CONTENT:", dir(db))

import config
print("CONFIG PATH:", config.__file__)
print("CONFIG CONTENT:", dir(config))

import sys
import os
import threading
import time
from datetime import datetime
from tkinter import messagebox, filedialog
import tkinter as tk

import customtkinter as ctk
import auth
import tasks as task_mod
from config import COLORS, APP_NAME
# config.py

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",
    "database": "task_manager"
}

APP_NAME = "Task Manager"

COLORS = {
    "bg":         "#222831",
    "primary":    "#00ADB5",
    "secondary":  "#393E46",
    "accent":     "#00ADB5",
    "accent2":    "#007A82",
    "text":       "#EEEEEE",
    "text_muted": "#AAAAAA",
    "card":       "#2D3340",
    "card_hover": "#353B48",
    "border":     "#444C5C",
    "sidebar":    "#1A1E26",
    "success":    "#4CAF50",
    "danger":     "#FF4C4C",
    "warning":    "#FFA500",
    "overdue":    "#FF6B6B",
    "high":       "#FF4C4C",
    "medium":     "#FFA500",
    "low":        "#4CAF50",
}
# ── Global theme ────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ═══════════════════════════════════════════════════════════
#  REUSABLE WIDGETS
# ═══════════════════════════════════════════════════════════

class GlowButton(ctk.CTkButton):
    """Accent button with hover glow effect."""
    def __init__(self, master, **kw):
        kw.setdefault("fg_color",     COLORS["accent"])
        kw.setdefault("hover_color",  COLORS["accent2"])
        kw.setdefault("text_color",   "#ffffff")
        kw.setdefault("corner_radius", 10)
        kw.setdefault("font", ctk.CTkFont("Segoe UI", 13, "bold"))
        kw.setdefault("height", 40)
        super().__init__(master, **kw)


class DangerButton(ctk.CTkButton):
    def __init__(self, master, **kw):
        kw.setdefault("fg_color",    COLORS["danger"])
        kw.setdefault("hover_color", "#c0392b")
        kw.setdefault("text_color",  "#ffffff")
        kw.setdefault("corner_radius", 10)
        kw.setdefault("font", ctk.CTkFont("Segoe UI", 12, "bold"))
        kw.setdefault("height", 34)
        super().__init__(master, **kw)


class Card(ctk.CTkFrame):
    def __init__(self, master, **kw):
        kw.setdefault("fg_color",     COLORS["card"])
        kw.setdefault("corner_radius", 14)
        super().__init__(master, **kw)


class SectionLabel(ctk.CTkLabel):
    def __init__(self, master, text, **kw):
        kw.setdefault("text_color", COLORS["text"])
        kw.setdefault("font", ctk.CTkFont("Segoe UI", 20, "bold"))
        super().__init__(master, text=text, **kw)


class MutedLabel(ctk.CTkLabel):
    def __init__(self, master, text, **kw):
        kw.setdefault("text_color", COLORS["text_muted"])
        kw.setdefault("font", ctk.CTkFont("Segoe UI", 12))
        super().__init__(master, text=text, **kw)


# ═══════════════════════════════════════════════════════════
#  AUTH WINDOW  (Login / Register)
# ═══════════════════════════════════════════════════════════

class AuthWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME + " — Login")
        self.geometry("460x560")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self._mode = "login"          # or "register"
        self._build()

    # ── Layout ───────────────────────────────────────────────
    def _build(self):
        # Logo / title
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(pady=(50, 10))
        ctk.CTkLabel(top, text="✦ TaskFlow Pro",
                     font=ctk.CTkFont("Segoe UI", 30, "bold"),
                     text_color=COLORS["accent"]).pack()
        ctk.CTkLabel(top, text="Your productivity command centre",
                     font=ctk.CTkFont("Segoe UI", 12),
                     text_color=COLORS["text_muted"]).pack(pady=(4, 0))

        # Card
        self._card = Card(self, width=380, height=340)
        self._card.pack(padx=40, pady=20)
        self._card.pack_propagate(False)
        self._render_form()

    def _render_form(self):
        for w in self._card.winfo_children():
            w.destroy()

        title = "Welcome Back" if self._mode == "login" else "Create Account"
        ctk.CTkLabel(self._card, text=title,
                     font=ctk.CTkFont("Segoe UI", 18, "bold"),
                     text_color=COLORS["text"]).pack(pady=(22, 4))

        # Username
        self._uname = ctk.CTkEntry(
            self._card, placeholder_text="Username",
            width=300, height=42, corner_radius=10,
            fg_color=COLORS["bg"], border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=ctk.CTkFont("Segoe UI", 13))
        self._uname.pack(pady=(12, 6))

        # Password
        self._pw = ctk.CTkEntry(
            self._card, placeholder_text="Password",
            width=300, height=42, corner_radius=10,
            fg_color=COLORS["bg"], border_color=COLORS["border"],
            text_color=COLORS["text"],
            show="•",
            font=ctk.CTkFont("Segoe UI", 13))
        self._pw.pack(pady=6)

        # Confirm password (register only)
        if self._mode == "register":
            self._pw2 = ctk.CTkEntry(
                self._card, placeholder_text="Confirm Password",
                width=300, height=42, corner_radius=10,
                fg_color=COLORS["bg"], border_color=COLORS["border"],
                text_color=COLORS["text"],
                show="•",
                font=ctk.CTkFont("Segoe UI", 13))
            self._pw2.pack(pady=6)

        # Error label
        self._err = ctk.CTkLabel(
            self._card, text="", text_color=COLORS["danger"],
            font=ctk.CTkFont("Segoe UI", 12))
        self._err.pack()

        # Submit
        label = "Login" if self._mode == "login" else "Register"
        GlowButton(self._card, text=label, width=300,
                   command=self._submit).pack(pady=(6, 0))

        # Toggle
        switch_txt = ("Don't have an account? Register"
                      if self._mode == "login"
                      else "Already have an account? Login")
        ctk.CTkButton(
            self._card, text=switch_txt,
            fg_color="transparent", hover=False,
            text_color=COLORS["accent"],
            font=ctk.CTkFont(family="Segoe UI", size=12, underline=True),
            command=self._toggle_mode).pack()

        # Session restore hint
        saved = auth.load_session()
        if saved and self._mode == "login":
            MutedLabel(self._card,
                       f"Resume as  {saved['username']}?").pack(pady=(4,0))
            ctk.CTkButton(
                self._card, text="Resume Session",
                fg_color="transparent",
                text_color=COLORS["accent2"],
                font=ctk.CTkFont(family="Segoe UI", size=11, underline=True),
                hover=False,
                command=lambda u=saved: self._open_main(u)).pack()

        self._uname.focus()

    def _toggle_mode(self):
        self._mode = "register" if self._mode == "login" else "login"
        self._render_form()

    def _submit(self):
        un = self._uname.get().strip()
        pw = self._pw.get()

        if self._mode == "login":
            ok, result = auth.login(un, pw)
            if ok:
                auth.save_session(result)
                self._open_main(result)
            else:
                self._err.configure(text=result)
        else:
            pw2 = self._pw2.get()
            if pw != pw2:
                self._err.configure(text="Passwords do not match.")
                return
            ok, result = auth.register(un, pw)
            if ok:
                user = auth.get_user_by_username_safe(un)
                self._open_main({"id": result, "username": un})
            else:
                self._err.configure(text=result)

    def _open_main(self, user: dict):
        self.destroy()
        app = MainApp(user)
        app.mainloop()


# ═══════════════════════════════════════════════════════════
#  SIDEBAR NAV
# ═══════════════════════════════════════════════════════════

NAV_ITEMS = [
    ("🏠", "Dashboard"),
    ("➕", "Add Task"),
    ("📋", "All Tasks"),
    ("✅", "Completed"),
    ("📤", "Export CSV"),
]


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_select, username, **kw):
        kw.setdefault("fg_color",     COLORS["sidebar"])
        kw.setdefault("width",        200)
        kw.setdefault("corner_radius", 0)
        super().__init__(master, **kw)
        self.pack_propagate(False)
        self._on_select = on_select
        self._buttons   = {}
        self._active    = None
        self._build(username)

    def _build(self, username):
        # App title
        ctk.CTkLabel(self, text="✦ TaskFlow",
                     font=ctk.CTkFont("Segoe UI", 20, "bold"),
                     text_color=COLORS["accent"]).pack(pady=(28, 4))
        ctk.CTkLabel(self, text=f"@{username}",
                     font=ctk.CTkFont("Segoe UI", 11),
                     text_color=COLORS["text_muted"]).pack(pady=(0, 20))

        ctk.CTkFrame(self, height=1, fg_color=COLORS["border"]).pack(
            fill="x", padx=16, pady=(0, 16))

        for icon, label in NAV_ITEMS:
            btn = ctk.CTkButton(
                self, text=f"  {icon}  {label}",
                width=168, height=42,
                anchor="w",
                corner_radius=10,
                fg_color="transparent",
                hover_color=COLORS["card"],
                text_color=COLORS["text_muted"],
                font=ctk.CTkFont("Segoe UI", 13),
                command=lambda l=label: self._select(l),
            )
            btn.pack(padx=16, pady=3)
            self._buttons[label] = btn

        # Spacer
        ctk.CTkFrame(self, fg_color="transparent").pack(expand=True)

        # Logout
        ctk.CTkFrame(self, height=1, fg_color=COLORS["border"]).pack(
            fill="x", padx=16, pady=(0, 8))
        ctk.CTkButton(
            self, text="  🚪  Logout",
            width=168, height=38,
            anchor="w", corner_radius=10,
            fg_color="transparent",
            hover_color=COLORS["danger"] + "33",
            text_color=COLORS["danger"],
            font=ctk.CTkFont("Segoe UI", 12),
            command=self._logout,
        ).pack(padx=16, pady=(0, 20))

    def _select(self, label):
        if self._active:
            self._buttons[self._active].configure(
                fg_color="transparent",
                text_color=COLORS["text_muted"])
        self._active = label
        self._buttons[label].configure(
            fg_color=COLORS["card"],
            text_color=COLORS["accent"])
        self._on_select(label)

    def _logout(self):
        auth.clear_session()
        self.master.destroy()
        w = AuthWindow()
        w.mainloop()

    def set_active(self, label):
        self._select(label)


# ═══════════════════════════════════════════════════════════
#  TASK CARD WIDGET
# ═══════════════════════════════════════════════════════════

class TaskCard(ctk.CTkFrame):
    PRIORITY_COLORS = {
        "High":   COLORS["high"],
        "Medium": COLORS["medium"],
        "Low":    COLORS["low"],
    }

    def __init__(self, master, task: dict,
                 on_toggle, on_edit, on_delete, **kw):
        kw.setdefault("fg_color",     COLORS["card"])
        kw.setdefault("corner_radius", 12)
        super().__init__(master, **kw)

        overdue = task_mod.is_overdue(task)
        pc      = self.PRIORITY_COLORS.get(task["priority"], COLORS["accent"])
        dl_str  = (task["deadline"].strftime("%d %b %Y  %H:%M")
                   if task["deadline"] else "No deadline")

        # Left accent bar
        bar_color = COLORS["overdue"] if overdue else pc
        ctk.CTkFrame(self, width=5, fg_color=bar_color,
                     corner_radius=4).pack(side="left",
                                           fill="y", padx=(8, 10), pady=8)

        # Body
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, pady=10)

        # Title row
        title_row = ctk.CTkFrame(body, fg_color="transparent")
        title_row.pack(fill="x")

        title_color = (COLORS["overdue"] if overdue
                       else ("#aaaaaa" if task["status"] == "Completed"
                             else COLORS["text"]))
        ctk.CTkLabel(
            title_row, text=task["title"],
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            text_color=title_color, anchor="w").pack(side="left")

        # Priority badge
        ctk.CTkLabel(
            title_row, text=f" {task['priority']} ",
            fg_color=pc + "33", text_color=pc,
            corner_radius=6,
            font=ctk.CTkFont("Segoe UI", 10, "bold")).pack(
                side="left", padx=8)

        if overdue:
            ctk.CTkLabel(
                title_row, text=" ⚠ OVERDUE ",
                fg_color=COLORS["overdue"] + "33",
                text_color=COLORS["overdue"],
                corner_radius=6,
                font=ctk.CTkFont("Segoe UI", 10, "bold")).pack(side="left")

        # Description
        if task.get("description"):
            desc = task["description"][:100] + ("…" if len(task["description"]) > 100 else "")
            MutedLabel(body, text=desc).pack(anchor="w", pady=(2, 0))

        # Deadline + status
        info_row = ctk.CTkFrame(body, fg_color="transparent")
        info_row.pack(fill="x", pady=(4, 0))
        MutedLabel(info_row, text=f"🕐 {dl_str}").pack(side="left")
        status_c = COLORS["success"] if task["status"] == "Completed" else COLORS["warning"]
        ctk.CTkLabel(
            info_row, text=task["status"],
            text_color=status_c,
            font=ctk.CTkFont("Segoe UI", 11, "bold")).pack(side="left", padx=12)

        # Action buttons
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(side="right", padx=10)

        toggle_icon = "↩" if task["status"] == "Completed" else "✓"
        toggle_tip  = "Mark Pending" if task["status"] == "Completed" else "Mark Done"
        ctk.CTkButton(
            btns, text=toggle_icon, width=36, height=36,
            corner_radius=8,
            fg_color=COLORS["success"] + "22",
            hover_color=COLORS["success"] + "44",
            text_color=COLORS["success"],
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            command=lambda: on_toggle(task),
            tooltip_text=toggle_tip,
        ).pack(pady=3)

        ctk.CTkButton(
            btns, text="✎", width=36, height=36,
            corner_radius=8,
            fg_color=COLORS["accent"] + "22",
            hover_color=COLORS["accent"] + "44",
            text_color=COLORS["accent"],
            font=ctk.CTkFont("Segoe UI", 14),
            command=lambda: on_edit(task),
        ).pack(pady=3)

        ctk.CTkButton(
            btns, text="✕", width=36, height=36,
            corner_radius=8,
            fg_color=COLORS["danger"] + "22",
            hover_color=COLORS["danger"] + "44",
            text_color=COLORS["danger"],
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            command=lambda: on_delete(task),
        ).pack(pady=3)


# ═══════════════════════════════════════════════════════════
#  MAIN APPLICATION WINDOW
# ═══════════════════════════════════════════════════════════

class MainApp(ctk.CTk):
    def __init__(self, user: dict):
        super().__init__()
        self.user      = user
        self.title(f"{APP_NAME}  —  {user['username']}")
        self.geometry("1100x680")
        self.minsize(900, 600)
        self.configure(fg_color=COLORS["bg"])

        self._theme_dark = True
        self._current_view = None

        self._build_layout()
        self.sidebar.set_active("Dashboard")
        self._check_upcoming_deadlines()

    # ── Layout skeleton ───────────────────────────────────────
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(
            self, on_select=self._show_view,
            username=self.user["username"])
        self.sidebar.grid(row=0, column=0, sticky="ns")

        self.content = ctk.CTkFrame(
            self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=0)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    # ── View router ───────────────────────────────────────────
    def _show_view(self, label):
        for w in self.content.winfo_children():
            w.destroy()
        self._current_view = label

        if label == "Dashboard":
            DashboardView(self.content, self.user).grid(
                row=0, column=0, sticky="nsew")
        elif label == "Add Task":
            TaskFormView(self.content, self.user,
                         on_save=lambda: self.sidebar.set_active("All Tasks")
                         ).grid(row=0, column=0, sticky="nsew")
        elif label == "All Tasks":
            TaskListView(self.content, self.user,
                         status_filter="All",
                         on_refresh=self._refresh_current).grid(
                             row=0, column=0, sticky="nsew")
        elif label == "Completed":
            TaskListView(self.content, self.user,
                         status_filter="Completed",
                         on_refresh=self._refresh_current).grid(
                             row=0, column=0, sticky="nsew")
        elif label == "Export CSV":
            self._do_export()
            self.sidebar.set_active(self._current_view or "Dashboard")

    def _refresh_current(self):
        if self._current_view:
            self._show_view(self._current_view)

    # ── CSV export ────────────────────────────────────────────
    def _do_export(self):
        fp = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Tasks to CSV",
        )
        if not fp:
            return
        ok, msg = task_mod.export_csv(self.user["id"], fp)
        if ok:
            messagebox.showinfo("Export Successful", msg)
        else:
            messagebox.showerror("Export Failed", msg)

    # ── Deadline notifications ────────────────────────────────
    def _check_upcoming_deadlines(self):
        def _check():
            upcoming = task_mod.get_upcoming(self.user["id"], hours=24)
            if upcoming:
                names = "\n".join(
                    f"• {t['title']} — "
                    f"{t['deadline'].strftime('%d %b %H:%M')}"
                    for t in upcoming[:5])
                self.after(0, lambda: messagebox.showwarning(
                    "⏰ Upcoming Deadlines",
                    f"You have {len(upcoming)} task(s) due in 24 h:\n\n{names}",
                ))
        threading.Thread(target=_check, daemon=True).start()


# ═══════════════════════════════════════════════════════════
#  DASHBOARD VIEW
# ═══════════════════════════════════════════════════════════

class DashboardView(ctk.CTkFrame):
    def __init__(self, master, user, **kw):
        kw.setdefault("fg_color", COLORS["bg"])
        super().__init__(master, **kw)
        self.user = user
        self.grid_columnconfigure((0,1,2,3), weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()
        self._start_clock()

    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, columnspan=4,
                 sticky="ew", padx=30, pady=(30, 10))

        self._clock_lbl = ctk.CTkLabel(
            hdr, text="",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=COLORS["text_muted"])
        self._clock_lbl.pack(side="right")

        ctk.CTkLabel(
            hdr, text=f"Good day, {self.user['username']} 👋",
            font=ctk.CTkFont("Segoe UI", 24, "bold"),
            text_color=COLORS["text"]).pack(side="left")

        # Stat cards
        stats = task_mod.get_stats(self.user["id"])
        cards = [
            ("📋", "Total",     stats["total"],     COLORS["accent"]),
            ("⏳", "Pending",   stats["pending"],   COLORS["warning"]),
            ("✅", "Completed", stats["completed"], COLORS["success"]),
            ("🔥", "Overdue",   stats["overdue"],   COLORS["danger"]),
        ]
        for col, (icon, label, val, color) in enumerate(cards):
            self._stat_card(col, icon, label, val, color)

        # Recent tasks
        ctk.CTkLabel(self, text="Recent Tasks",
                     font=ctk.CTkFont("Segoe UI", 16, "bold"),
                     text_color=COLORS["text"]).grid(
                         row=2, column=0, columnspan=4,
                         sticky="w", padx=30, pady=(20, 6))

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"])
        scroll.grid(row=3, column=0, columnspan=4,
                    sticky="nsew", padx=30, pady=(0, 20))
        self.grid_rowconfigure(3, weight=1)

        recent = task_mod.get_tasks(
            self.user["id"], sort_by="created")[:8]
        if not recent:
            MutedLabel(scroll, text="No tasks yet. Click Add Task to begin."
                       ).pack(pady=40)
        else:
            for t in recent:
                TaskCard(
                    scroll, t,
                    on_toggle=self._toggle,
                    on_edit=self._edit,
                    on_delete=self._delete,
                ).pack(fill="x", pady=4)

    def _stat_card(self, col, icon, label, val, color):
        card = Card(self)
        card.grid(row=1, column=col, padx=10, pady=10, sticky="ew")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=20, pady=18, fill="both")
        ctk.CTkLabel(inner, text=icon,
                     font=ctk.CTkFont("Segoe UI", 28)).pack(anchor="w")
        ctk.CTkLabel(inner, text=str(val),
                     font=ctk.CTkFont("Segoe UI", 32, "bold"),
                     text_color=color).pack(anchor="w")
        MutedLabel(inner, text=label).pack(anchor="w")

    def _start_clock(self):
        def _tick():
            while True:
                now = datetime.now().strftime("%A, %d %B %Y   %H:%M:%S")
                try:
                    self._clock_lbl.configure(text=now)
                except Exception:
                    break
                time.sleep(1)
        threading.Thread(target=_tick, daemon=True).start()

    # quick actions from dashboard cards
    def _toggle(self, task):
        task_mod.toggle_status(task["id"], task["status"])
        self._rebuild()

    def _edit(self, task):
        EditTaskDialog(self, task, self.user, on_save=self._rebuild)

def _delete(self, task):
    if messagebox.askyesno(
        "Delete Task",
        f"Delete \"{task['title']}\"?\nThis cannot be undone."
    ):
        task_mod.remove_task(task["id"])
        self._rebuild()

    def _rebuild(self):
        for w in self.winfo_children():
            w.destroy()
        self._build()
        self._start_clock()


# ═══════════════════════════════════════════════════════════
#  ADD / EDIT TASK FORM
# ═══════════════════════════════════════════════════════════

class TaskFormView(ctk.CTkFrame):
    """Standalone view for adding a new task."""
    def __init__(self, master, user, on_save=None, **kw):
        kw.setdefault("fg_color", COLORS["bg"])
        super().__init__(master, **kw)
        self.user    = user
        self.on_save = on_save
        self._build()

    def _build(self):
        SectionLabel(self, text="✦ Add New Task").pack(
            anchor="w", padx=40, pady=(30, 4))
        MutedLabel(self, text="Fill in the details below and hit Save."
                   ).pack(anchor="w", padx=40)

        card = Card(self)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(padx=30, pady=25, fill="both", expand=True)
        form.grid_columnconfigure((0,1), weight=1)

        # Fields
        self._title = _labeled_entry(form, "Task Title *", 0, 0, span=2)
        self._desc  = _labeled_textbox(form, "Description", 1, 0, span=2)
        self._dl    = _labeled_entry(form, "Deadline  (YYYY-MM-DD HH:MM)", 2, 0)
        self._prior = _labeled_option(form, "Priority",
                                       ["High", "Medium", "Low"], 2, 1)

        # Error
        self._err = ctk.CTkLabel(form, text="",
                                  text_color=COLORS["danger"],
                                  font=ctk.CTkFont("Segoe UI", 12))
        self._err.grid(row=3, column=0, columnspan=2, pady=6)

        # Buttons
        btn_row = ctk.CTkFrame(form, fg_color="transparent")
        btn_row.grid(row=4, column=0, columnspan=2)
        GlowButton(btn_row, text="💾  Save Task",
                   width=180, command=self._save).pack(
                       side="left", padx=10)
        ctk.CTkButton(btn_row, text="Clear",
                      width=100, fg_color=COLORS["border"],
                      hover_color=COLORS["card_hover"],
                      command=self._clear).pack(side="left")

    def _save(self):
        ok, result = task_mod.add_task(
            self.user["id"],
            self._title.get(),
            self._desc.get("1.0", "end").strip(),
            self._dl.get(),
            self._prior.get(),
        )
        if ok:
            messagebox.showinfo("Success", "Task added successfully! ✅")
            self._clear()
            if self.on_save:
                self.on_save()
        else:
            self._err.configure(text=result)

    def _clear(self):
        self._title.delete(0, "end")
        self._desc.delete("1.0", "end")
        self._dl.delete(0, "end")


# ═══════════════════════════════════════════════════════════
#  TASK LIST VIEW
# ═══════════════════════════════════════════════════════════

class TaskListView(ctk.CTkFrame):
    def __init__(self, master, user, status_filter="All",
                 on_refresh=None, **kw):
        kw.setdefault("fg_color", COLORS["bg"])
        super().__init__(master, **kw)
        self.user          = user
        self.status_filter = status_filter
        self.on_refresh    = on_refresh
        self._sort_by      = "deadline"
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()

    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=30, pady=(28, 4))
        hdr.grid_columnconfigure(1, weight=1)

        title = ("All Tasks" if self.status_filter == "All"
                 else "✅ Completed Tasks")
        SectionLabel(self, text=title).grid(
            row=0, column=0, sticky="w", padx=30, pady=(28,0))

        # Toolbar
        tb = ctk.CTkFrame(self, fg_color="transparent")
        tb.grid(row=1, column=0, sticky="ew", padx=30, pady=8)

        self._search = ctk.CTkEntry(
            tb, placeholder_text="🔍  Search tasks…",
            width=260, height=38, corner_radius=10,
            fg_color=COLORS["card"], border_color=COLORS["border"],
            text_color=COLORS["text"],
            font=ctk.CTkFont("Segoe UI", 13))
        self._search.pack(side="left", padx=(0, 10))
        self._search.bind("<Return>", lambda _: self._reload())

        GlowButton(tb, text="Search", width=90,
                   command=self._reload).pack(side="left", padx=(0, 20))

        MutedLabel(tb, text="Sort:").pack(side="left")
        self._sort_var = ctk.StringVar(value="deadline")
        sort_menu = ctk.CTkOptionMenu(
            tb, variable=self._sort_var,
            values=["deadline", "priority", "created", "title"],
            width=120, fg_color=COLORS["card"],
            button_color=COLORS["accent"],
            text_color=COLORS["text"],
            command=lambda _: self._reload())
        sort_menu.pack(side="left", padx=8)

        # Scroll list
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"])
        self._scroll.grid(row=2, column=0, sticky="nsew",
                          padx=30, pady=(0, 20))

        self._reload()

    def _reload(self):
        for w in self._scroll.winfo_children():
            w.destroy()

        # Loading indicator
        lbl = MutedLabel(self._scroll, text="Loading…")
        lbl.pack(pady=20)
        self.update()

        task_list = task_mod.get_tasks(
            self.user["id"],
            status_filter=self.status_filter,
            search=self._search.get() or None,
            sort_by=self._sort_var.get(),
        )
        lbl.destroy()

        if not task_list:
            MutedLabel(self._scroll,
                       text="No tasks found.").pack(pady=40)
            return

        for t in task_list:
            TaskCard(
                self._scroll, t,
                on_toggle=self._toggle,
                on_edit=self._edit,
                on_delete=self._delete,
            ).pack(fill="x", pady=4)

    def _toggle(self, task):
        task_mod.toggle_status(task["id"], task["status"])
        self._reload()

    def _edit(self, task):
        EditTaskDialog(self, task, self.user, on_save=self._reload)

def _delete(self, task):
    if messagebox.askyesno(
        "Delete Task",
        f"Are you sure you want to delete:\n\"{task['title']}\"?"
    ):
        task_mod.remove_task(task["id"])
        self._reload()


# ═══════════════════════════════════════════════════════════
#  EDIT TASK DIALOG
# ═══════════════════════════════════════════════════════════

class EditTaskDialog(ctk.CTkToplevel):
    def __init__(self, master, task: dict, user, on_save=None):
        super().__init__(master)
        self.task    = task
        self.user    = user
        self.on_save = on_save
        self.title("Edit Task")
        self.geometry("540x500")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["bg"])
        self.grab_set()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Edit Task",
                     font=ctk.CTkFont("Segoe UI", 20, "bold"),
                     text_color=COLORS["text"]).pack(pady=(24,6))

        card = Card(self)
        card.pack(fill="both", expand=True, padx=24, pady=10)

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(padx=24, pady=20, fill="both", expand=True)
        form.grid_columnconfigure((0,1), weight=1)

        self._title  = _labeled_entry(form, "Title *", 0, 0, span=2,
                                       default=self.task["title"])
        self._desc   = _labeled_textbox(form, "Description", 1, 0, span=2,
                                         default=self.task.get("description",""))
        dl_val = (self.task["deadline"].strftime("%Y-%m-%d %H:%M")
                  if self.task["deadline"] else "")
        self._dl     = _labeled_entry(form, "Deadline", 2, 0,
                                       default=dl_val)
        self._prior  = _labeled_option(form, "Priority",
                                        ["High","Medium","Low"], 2, 1,
                                        default=self.task["priority"])
        self._status = _labeled_option(form, "Status",
                                        ["Pending","Completed"], 3, 0,
                                        default=self.task["status"])

        self._err = ctk.CTkLabel(form, text="",
                                  text_color=COLORS["danger"],
                                  font=ctk.CTkFont("Segoe UI", 12))
        self._err.grid(row=4, column=0, columnspan=2, pady=4)

        btn_row = ctk.CTkFrame(form, fg_color="transparent")
        btn_row.grid(row=5, column=0, columnspan=2)
        GlowButton(btn_row, text="💾  Update Task", width=180,
                   command=self._save).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="Cancel", width=100,
                      fg_color=COLORS["border"],
                      hover_color=COLORS["card_hover"],
                      command=self.destroy).pack(side="left")

    def _save(self):
        ok, result = task_mod.edit_task(
            self.task["id"],
            self._title.get(),
            self._desc.get("1.0", "end").strip(),
            self._dl.get(),
            self._prior.get(),
            self._status.get(),
        )
        if ok:
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            self._err.configure(text=result)


# ═══════════════════════════════════════════════════════════
#  FORM HELPERS
# ═══════════════════════════════════════════════════════════

def _labeled_entry(parent, label, row, col,
                   span=1, default="") -> ctk.CTkEntry:
    MutedLabel(parent, text=label).grid(
        row=row*2, column=col, columnspan=span,
        sticky="w", padx=8, pady=(8, 2))
    e = ctk.CTkEntry(parent, height=40, corner_radius=8,
                      fg_color=COLORS["bg"],
                      border_color=COLORS["border"],
                      text_color=COLORS["text"],
                      font=ctk.CTkFont("Segoe UI", 13))
    e.grid(row=row*2+1, column=col, columnspan=span,
           sticky="ew", padx=8, pady=(0, 4))
    if default:
        e.insert(0, default)
    return e


def _labeled_textbox(parent, label, row, col,
                     span=1, default="") -> ctk.CTkTextbox:
    MutedLabel(parent, text=label).grid(
        row=row*2, column=col, columnspan=span,
        sticky="w", padx=8, pady=(8, 2))
    tb = ctk.CTkTextbox(parent, height=80, corner_radius=8,
                         fg_color=COLORS["bg"],
                         border_color=COLORS["border"],
                         text_color=COLORS["text"],
                         font=ctk.CTkFont("Segoe UI", 13))
    tb.grid(row=row*2+1, column=col, columnspan=span,
            sticky="ew", padx=8, pady=(0, 4))
    if default:
        tb.insert("1.0", default)
    return tb


def _labeled_option(parent, label, values, row, col,
                    span=1, default=None) -> ctk.CTkOptionMenu:
    MutedLabel(parent, text=label).grid(
        row=row*2, column=col, columnspan=span,
        sticky="w", padx=8, pady=(8, 2))
    var = ctk.StringVar(value=default or values[0])
    om = ctk.CTkOptionMenu(parent, variable=var, values=values,
                            fg_color=COLORS["card"],
                            button_color=COLORS["accent"],
                            text_color=COLORS["text"],
                            height=40, corner_radius=8)
    om.grid(row=row*2+1, column=col, columnspan=span,
            sticky="ew", padx=8, pady=(0, 4))
    return om


# ═══════════════════════════════════════════════════════════
#  MONKEY-PATCH: expose get_user_by_username_safe in auth.py
# ═══════════════════════════════════════════════════════════
import db as _db
auth.get_user_by_username_safe = _db.get_user_by_username


# ═══════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════
if __name__ == "__main__":
    # 1. Init DB
    ok, msg = db.initialise_database()
    if not ok:
        import tkinter.messagebox as mb
        root = tk.Tk(); root.withdraw()
        mb.showerror(
            "Database Error",
            f"Could not connect to MySQL:\n\n{msg}\n\n"
            "Please check config.py and ensure MySQL is running.",
        )
        sys.exit(1)

    # 2. Launch auth window
    app = AuthWindow()
    app.mainloop()