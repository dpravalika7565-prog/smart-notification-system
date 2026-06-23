import csv
from pathlib import Path

from task import Task


CSV_FIELDS = ("id", "title", "priority", "reminder_time", "notified")


class TaskStorage:
    """Handles all CSV read/write operations for tasks."""

    def __init__(self, csv_path: str = "tasks.csv") -> None:
        self.csv_path = Path(csv_path)
        self.ensure_file()

    def ensure_file(self) -> None:
        """Create the CSV file with a header when it does not exist yet."""
        if not self.csv_path.exists() or self.csv_path.stat().st_size == 0:
            with self.csv_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
                writer.writeheader()

    def load_tasks(self) -> list[Task]:
        """Read every valid task from the CSV file."""
        self.ensure_file()
        with self.csv_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            return [Task.from_row(row) for row in reader if row.get("id")]

    def save_tasks(self, tasks: list[Task]) -> None:
        """Replace the CSV contents with the provided task list."""
        with self.csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            writer.writerows(task.to_row() for task in tasks)

    def add_task(self, title: str, priority: str, reminder_time) -> Task:
        """Add one task and persist it immediately."""
        tasks = self.load_tasks()
        next_id = max((task.task_id for task in tasks), default=0) + 1
        task = Task(next_id, title, priority, reminder_time)
        tasks.append(task)
        self.save_tasks(tasks)
        return task

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True when a task was removed."""
        tasks = self.load_tasks()
        remaining_tasks = [task for task in tasks if task.task_id != task_id]

        if len(remaining_tasks) == len(tasks):
            return False

        self.save_tasks(remaining_tasks)
        return True
