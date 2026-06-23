# Smart Notification System

A Tkinter desktop app for managing reminder tasks with CSV storage, desktop notifications, sound alerts, priority color coding, daily summaries, and smart priority recommendations.

## Features

- Add tasks with reminder date/time
- Set task priority: High, Medium, or Low
- Save and load tasks from `tasks.csv`
- View all tasks in a Tkinter table
- Delete selected tasks
- Color-code tasks by priority
- Send desktop notifications using Plyer
- Play a sound alert when a reminder is due
- Show a daily task summary
- Recommend the next task based on priority and reminder time

## Project Structure

```text
smart-notification-system/
├── gui.py
├── main.py
├── notifier.py
├── recommendations.py
├── scheduler.py
├── storage.py
├── task.py
├── tasks.csv
├── requirements.txt
└── README.md
```

## Setup

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run The GUI

```powershell
python main.py
```

## Run The CLI

```powershell
python main.py --cli
```

## Reminder Time Format

Use this exact format when adding a task:

```text
YYYY-MM-DD HH:MM
```

Example:

```text
2026-06-23 20:30
```
