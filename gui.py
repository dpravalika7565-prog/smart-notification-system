import tkinter as tk
from tkinter import messagebox, ttk

from recommendations import build_daily_summary, build_smart_recommendation
from scheduler import notify_due_tasks
from storage import TaskStorage
from task import DATETIME_FORMAT, VALID_PRIORITIES, normalize_priority, parse_reminder_time


DISPLAY_DATETIME_FORMAT = "YYYY-MM-DD HH:MM"
PRIORITY_COLORS = {
    "High": "#ffe1e1",
    "Medium": "#fff4cf",
    "Low": "#ddf7df",
}


class SmartNotificationApp:
    """Tkinter GUI for managing notification tasks."""

    def __init__(self, root: tk.Tk, storage: TaskStorage) -> None:
        self.root = root
        self.storage = storage

        self.root.title("Smart Notification System")
        self.root.geometry("840x560")
        self.root.minsize(760, 480)

        self.title_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="Medium")
        self.reminder_var = tk.StringVar()
        self.recommendation_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        self._build_layout()
        self.refresh_tasks()
        self._schedule_reminder_check()

    def _build_layout(self) -> None:
        """Create and place all GUI widgets."""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        form = ttk.Frame(self.root, padding=12)
        form.grid(row=0, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Task").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(form, textvariable=self.title_var).grid(row=0, column=1, sticky="ew")

        ttk.Label(form, text="Priority").grid(row=0, column=2, sticky="w", padx=(12, 8))
        priority_box = ttk.Combobox(
            form,
            textvariable=self.priority_var,
            values=VALID_PRIORITIES,
            state="readonly",
            width=10,
        )
        priority_box.grid(row=0, column=3, sticky="ew")

        ttk.Label(form, text="Reminder").grid(row=1, column=0, sticky="w", pady=(10, 0))
        ttk.Entry(form, textvariable=self.reminder_var).grid(
            row=1, column=1, sticky="ew", pady=(10, 0)
        )
        ttk.Label(form, text=DISPLAY_DATETIME_FORMAT).grid(
            row=1, column=2, sticky="w", padx=(12, 8), pady=(10, 0)
        )
        ttk.Button(form, text="Add Task", command=self.add_task).grid(
            row=1, column=3, sticky="ew", pady=(10, 0)
        )

        table_frame = ttk.Frame(self.root, padding=(12, 0, 12, 8))
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        columns = ("id", "title", "priority", "reminder", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Task")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("reminder", text="Reminder Time")
        self.tree.heading("status", text="Status")
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("title", width=320)
        self.tree.column("priority", width=100, anchor="center")
        self.tree.column("reminder", width=160, anchor="center")
        self.tree.column("status", width=100, anchor="center")

        for priority, color in PRIORITY_COLORS.items():
            self.tree.tag_configure(priority, background=color)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        actions = ttk.Frame(self.root, padding=(12, 0, 12, 8))
        actions.grid(row=2, column=0, sticky="ew")
        actions.columnconfigure(3, weight=1)

        ttk.Button(actions, text="Delete Selected", command=self.delete_selected).grid(
            row=0, column=0, padx=(0, 8)
        )
        ttk.Button(actions, text="Check Reminders", command=self.check_reminders).grid(
            row=0, column=1, padx=(0, 8)
        )
        ttk.Button(actions, text="Daily Summary", command=self.show_daily_summary).grid(
            row=0, column=2, padx=(0, 8)
        )

        recommendation = ttk.Label(
            self.root,
            textvariable=self.recommendation_var,
            padding=(12, 8),
            font=("Segoe UI", 10, "bold"),
        )
        recommendation.grid(row=3, column=0, sticky="ew")

        status = ttk.Label(self.root, textvariable=self.status_var, padding=(12, 6))
        status.grid(row=4, column=0, sticky="ew")

    def add_task(self) -> None:
        """Validate GUI input and save a new task."""
        title = self.title_var.get().strip()
        if not title:
            messagebox.showerror("Missing task", "Task title cannot be empty.")
            return

        try:
            priority = normalize_priority(self.priority_var.get())
            reminder_time = parse_reminder_time(self.reminder_var.get())
        except ValueError as error:
            messagebox.showerror("Invalid task", str(error))
            return

        task = self.storage.add_task(title, priority, reminder_time)
        self.title_var.set("")
        self.priority_var.set("Medium")
        self.reminder_var.set("")
        self.status_var.set(f"Added task ID {task.task_id}.")
        self.refresh_tasks()

    def delete_selected(self) -> None:
        """Delete the currently selected task from the table and CSV."""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showinfo("Select task", "Choose a task to delete.")
            return

        task_id = int(self.tree.item(selected_item[0], "values")[0])
        if self.storage.delete_task(task_id):
            self.status_var.set(f"Deleted task ID {task_id}.")
            self.refresh_tasks()

    def refresh_tasks(self) -> None:
        """Reload tasks from CSV and refresh the color-coded table."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        tasks = self.storage.load_tasks()
        for task in tasks:
            status = "Notified" if task.notified else "Pending"
            self.tree.insert(
                "",
                "end",
                values=(
                    task.task_id,
                    task.title,
                    task.priority,
                    task.reminder_time.strftime(DATETIME_FORMAT),
                    status,
                ),
                tags=(task.priority,),
            )

        self.recommendation_var.set(build_smart_recommendation(tasks))

    def check_reminders(self) -> None:
        """Run one reminder check and update the table afterward."""
        sent_count = notify_due_tasks(self.storage)
        self.status_var.set(f"Sent {sent_count} notification(s).")
        self.refresh_tasks()

    def show_daily_summary(self) -> None:
        """Display a daily summary dialog for today's tasks."""
        summary = build_daily_summary(self.storage.load_tasks())
        messagebox.showinfo("Daily Task Summary", summary)

    def _schedule_reminder_check(self) -> None:
        """Check due reminders every 30 seconds while the GUI is open."""
        sent_count = notify_due_tasks(self.storage)
        if sent_count:
            self.status_var.set(f"Sent {sent_count} notification(s).")
            self.refresh_tasks()
        self.root.after(30000, self._schedule_reminder_check)


def launch_gui() -> None:
    """Start the Tkinter application."""
    root = tk.Tk()
    app = SmartNotificationApp(root, TaskStorage("tasks.csv"))
    root.mainloop()
