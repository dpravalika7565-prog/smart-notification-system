from datetime import datetime
from time import sleep

from notifier import send_task_notification
from storage import TaskStorage


def notify_due_tasks(storage: TaskStorage) -> int:
    """Send notifications for due tasks that have not been notified yet."""
    tasks = storage.load_tasks()
    now = datetime.now()
    sent_count = 0

    for task in tasks:
        if not task.notified and task.reminder_time <= now:
            send_task_notification(task)
            task.notified = True
            sent_count += 1

    if sent_count:
        storage.save_tasks(tasks)

    return sent_count


def run_reminder_loop(storage: TaskStorage, interval_seconds: int = 30) -> None:
    """Keep checking the CSV file and notify whenever reminders become due."""
    print("Reminder service is running. Press Ctrl+C to stop.")
    try:
        while True:
            sent_count = notify_due_tasks(storage)
            if sent_count:
                print(f"Sent {sent_count} notification(s).")
            sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\nReminder service stopped.")
