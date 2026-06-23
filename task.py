from dataclasses import dataclass
from datetime import datetime


VALID_PRIORITIES = ("High", "Medium", "Low")
DATETIME_FORMAT = "%Y-%m-%d %H:%M"


@dataclass
class Task:
    """Represents one reminder task stored in the CSV file."""

    task_id: int
    title: str
    priority: str
    reminder_time: datetime
    notified: bool = False

    def to_row(self) -> dict[str, str]:
        """Convert a task into strings that can be written to CSV."""
        return {
            "id": str(self.task_id),
            "title": self.title,
            "priority": self.priority,
            "reminder_time": self.reminder_time.strftime(DATETIME_FORMAT),
            "notified": "yes" if self.notified else "no",
        }

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Task":
        """Create a Task object from a CSV row."""
        return cls(
            task_id=int(row["id"]),
            title=row["title"],
            priority=row["priority"],
            reminder_time=datetime.strptime(row["reminder_time"], DATETIME_FORMAT),
            notified=row.get("notified", "no").strip().lower() == "yes",
        )


def parse_reminder_time(value: str) -> datetime:
    """Parse and validate the reminder date/time typed by the user."""
    return datetime.strptime(value.strip(), DATETIME_FORMAT)


def normalize_priority(value: str) -> str:
    """Return a consistently capitalized priority or raise ValueError."""
    priority = value.strip().capitalize()
    if priority not in VALID_PRIORITIES:
        raise ValueError("Priority must be High, Medium, or Low.")
    return priority
