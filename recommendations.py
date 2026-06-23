from collections import Counter
from datetime import date

from task import Task


PRIORITY_ORDER = {"High": 1, "Medium": 2, "Low": 3}


def sort_tasks_by_priority(tasks: list[Task]) -> list[Task]:
    """Return tasks ordered by priority first and reminder time second."""
    return sorted(
        tasks,
        key=lambda task: (PRIORITY_ORDER.get(task.priority, 99), task.reminder_time),
    )


def build_smart_recommendation(tasks: list[Task]) -> str:
    """Create a useful recommendation from the current pending tasks."""
    pending_tasks = [task for task in tasks if not task.notified]
    if not pending_tasks:
        return "No pending tasks. Add a new reminder when needed."

    ordered_tasks = sort_tasks_by_priority(pending_tasks)
    top_task = ordered_tasks[0]

    if top_task.priority == "High":
        return f"Focus first on high priority task: {top_task.title}"
    if top_task.priority == "Medium":
        return f"Next best task to plan: {top_task.title}"
    return f"Low priority task can be handled when free: {top_task.title}"


def build_daily_summary(tasks: list[Task], summary_date: date | None = None) -> str:
    """Summarize today's tasks by count, priority, and notification status."""
    summary_date = summary_date or date.today()
    todays_tasks = [
        task for task in tasks if task.reminder_time.date() == summary_date
    ]

    if not todays_tasks:
        return "No tasks scheduled for today."

    priority_counts = Counter(task.priority for task in todays_tasks)
    notified_count = sum(1 for task in todays_tasks if task.notified)
    pending_count = len(todays_tasks) - notified_count

    lines = [
        f"Today's tasks: {len(todays_tasks)}",
        f"Pending: {pending_count}",
        f"Notified: {notified_count}",
        f"High: {priority_counts.get('High', 0)}",
        f"Medium: {priority_counts.get('Medium', 0)}",
        f"Low: {priority_counts.get('Low', 0)}",
        "",
        build_smart_recommendation(todays_tasks),
    ]
    return "\n".join(lines)
