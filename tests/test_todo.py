from pathlib import Path
import json
import pytest

import todo


def test_add_and_list(tmp_path, monkeypatch):
    data_file = tmp_path / "todo_test.json"
    monkeypatch.setattr(todo, "DATA_FILE", data_file)

    todo.clear_tasks()
    t = todo.add_task("Test task")
    assert t["id"] == 1
    all_tasks = todo.list_tasks()
    assert len(all_tasks) == 1
    assert all_tasks[0]["title"] == "Test task"


def test_mark_done_and_remove(tmp_path, monkeypatch):
    data_file = tmp_path / "todo_test.json"
    monkeypatch.setattr(todo, "DATA_FILE", data_file)

    todo.clear_tasks()
    todo.add_task("Task 1")
    todo.add_task("Task 2")

    assert todo.mark_done(1)
    tasks = todo.list_tasks()
    assert any(t for t in tasks if t["id"] == 1 and t["done"])

    assert todo.remove_task(1)
    tasks = todo.list_tasks()
    assert all(t["id"] != 1 for t in tasks)


def test_edit(tmp_path, monkeypatch):
    data_file = tmp_path / "todo_test.json"
    monkeypatch.setattr(todo, "DATA_FILE", data_file)

    todo.clear_tasks()
    todo.add_task("Old")
    assert todo.edit_task(1, "New")
    tasks = todo.list_tasks()
    assert tasks[0]["title"] == "New"
