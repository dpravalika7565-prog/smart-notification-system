import sys
from datetime import datetime

from gui import launch_gui
from scheduler import notify_due_tasks, run_reminder_loop
from storage import TaskStorage
from task import DATETIME_FORMAT, normalize_priority, parse_reminder_time


DISPLAY_DATETIME_FORMAT = "YYYY-MM-DD HH:MM"


def print_menu() -> None:
    """Display the available user actions."""
    print("\nSmart Notification System")
    print("1. Add task")
    print("2. View all tasks")
    print("3. Delete task")
    print("4. Check reminders now")
    print("5. Start reminder service")
    print("6. Exit")


def add_task(storage: TaskStorage) -> None:
    """Collect task details from the user and save the task."""
    title = input("Task title: ").strip()
    if not title:
        print("Task title cannot be empty.")
        return

    try:
        priority = normalize_priority(input("Priority (High/Medium/Low): "))
        reminder_time = parse_reminder_time(
            input(f"Reminder time ({DISPLAY_DATETIME_FORMAT}): ")
        )
    except ValueError as error:
        print(f"Invalid input: {error}")
        return

    task = storage.add_task(title, priority, reminder_time)
    print(f"Task added with ID {task.task_id}.")


def view_tasks(storage: TaskStorage) -> None:
    """Print every task in a readable table."""
    tasks = storage.load_tasks()
    if not tasks:
        print("No tasks found.")
        return

    print("\nID | Priority | Reminder Time    | Status   | Title")
    print("-" * 65)
    for task in tasks:
        status = "Notified" if task.notified else "Pending"
        reminder = task.reminder_time.strftime(DATETIME_FORMAT)
        print(f"{task.task_id:>2} | {task.priority:<8} | {reminder} | {status:<8} | {task.title}")


def delete_task(storage: TaskStorage) -> None:
    """Delete a task selected by its numeric ID."""
    try:
        task_id = int(input("Enter task ID to delete: ").strip())
    except ValueError:
        print("Task ID must be a number.")
        return

    if storage.delete_task(task_id):
        print("Task deleted.")
    else:
        print("Task not found.")


def check_reminders(storage: TaskStorage) -> None:
    """Run a one-time check for reminders that are already due."""
    sent_count = notify_due_tasks(storage)
    print(f"Sent {sent_count} notification(s) at {datetime.now().strftime(DATETIME_FORMAT)}.")


def main() -> None:
    """Run the command-line application."""
    storage = TaskStorage("tasks.csv")

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_task(storage)
        elif choice == "2":
            view_tasks(storage)
        elif choice == "3":
            delete_task(storage)
        elif choice == "4":
            check_reminders(storage)
        elif choice == "5":
            run_reminder_loop(storage)
        elif choice == "6":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Please select 1-6.")


if __name__ == "__main__":
    if "--cli" not in sys.argv:
        launch_gui()
        raise SystemExit

    main()
