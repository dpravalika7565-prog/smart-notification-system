from plyer import notification

from task import Task


def play_alert_sound() -> None:
    """Play a short alert sound when a reminder becomes due."""
    try:
        import winsound

        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
    except Exception:
        # Sound support differs by operating system, so notifications still work
        # even if the local sound API is unavailable.
        pass


def send_task_notification(task: Task) -> None:
    """Show a desktop notification and play an alert for a due task."""
    play_alert_sound()
    notification.notify(
        title=f"{task.priority} priority reminder",
        message=task.title,
        app_name="Smart Notification System",
        timeout=10,
    )
