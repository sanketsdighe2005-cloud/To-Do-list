"""Simple CLI To-Do list with JSON persistence

Usage examples:
    python todo.py add "Buy milk"
    python todo.py list
    python todo.py done 1
    python todo.py remove 1
    python todo.py edit 1 "Buy almond milk"
    python todo.py clear
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

DATA_FILE = Path(__file__).parent / ".todo.json"

# -- Persistence helpers -----------------------------------------------------

def load_tasks() -> List[Dict[str, Any]]:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def save_tasks(tasks: List[Dict[str, Any]]) -> None:
    DATA_FILE.write_text(json.dumps(tasks, indent=2, ensure_ascii=False), encoding="utf-8")


# -- Business logic ----------------------------------------------------------

def next_id(tasks: List[Dict[str, Any]]) -> int:
    if not tasks:
        return 1
    return max(t["id"] for t in tasks) + 1


def add_task(title: str) -> Dict[str, Any]:
    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "title": title,
        "done": False,
        "created": datetime.utcnow().isoformat() + "Z",
    }
    tasks.append(task)
    save_tasks(tasks)
    return task


def list_tasks(show_all: bool = True) -> List[Dict[str, Any]]:
    tasks = load_tasks()
    if show_all:
        return tasks
    return [t for t in tasks if not t.get("done")]


def mark_done(task_id: int) -> bool:
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = True
            save_tasks(tasks)
            return True
    return False


def remove_task(task_id: int) -> bool:
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != task_id]
    if len(new_tasks) == len(tasks):
        return False
    save_tasks(new_tasks)
    return True


def edit_task(task_id: int, title: str) -> bool:
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["title"] = title
            save_tasks(tasks)
            return True
    return False


def clear_tasks() -> None:
    save_tasks([])


# -- CLI --------------------------------------------------------------------

def print_tasks(tasks: List[Dict[str, Any]]) -> None:
    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        status = "✔" if t.get("done") else " "
        print(f"[{status}] {t['id']:3d}: {t['title']}")


def main(argv: List[str] | None = None):
    parser = argparse.ArgumentParser(description="Simple to-do list (JSON storage)")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", nargs="+", help="Task title")

    p_list = sub.add_parser("list", help="List tasks")
    p_list.add_argument("--all", action="store_true", help="Show all tasks (default)")
    p_list.add_argument("--pending", action="store_true", help="Show only pending tasks")

    p_done = sub.add_parser("done", help="Mark task done")
    p_done.add_argument("id", type=int)

    p_remove = sub.add_parser("remove", help="Remove task")
    p_remove.add_argument("id", type=int)

    p_edit = sub.add_parser("edit", help="Edit task title")
    p_edit.add_argument("id", type=int)
    p_edit.add_argument("title", nargs="+", help="New title")

    p_clear = sub.add_parser("clear", help="Remove all tasks (destructive)")

    args = parser.parse_args(argv)

    if args.command == "add":
        title = " ".join(args.title)
        task = add_task(title)
        print(f"Added: {task['id']}: {task['title']}")

    elif args.command == "list" or args.command is None:
        if args is None:
            ts = list_tasks()
        else:
            if getattr(args, "pending", False):
                ts = list_tasks(show_all=False)
            else:
                ts = list_tasks(show_all=True)
        print_tasks(ts)

    elif args.command == "done":
        ok = mark_done(args.id)
        print("OK" if ok else "Task not found")

    elif args.command == "remove":
        ok = remove_task(args.id)
        print("Removed" if ok else "Task not found")

    elif args.command == "edit":
        title = " ".join(args.title)
        ok = edit_task(args.id, title)
        print("Updated" if ok else "Task not found")

    elif args.command == "clear":
        confirm = input("Are you sure you want to remove ALL tasks? (y/N): ")
        if confirm.lower().startswith("y"):
            clear_tasks()
            print("All tasks removed")
        else:
            print("Aborted")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
