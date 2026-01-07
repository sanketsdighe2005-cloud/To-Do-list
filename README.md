# To-Do List (Python)

A tiny command-line to-do list application that stores tasks in a local JSON file (`.todo.json`).

## Quick start

- Add a task:

  ```bash
  python todo.py add "Buy milk"
  ```

- List tasks:

  ```bash
  python todo.py list
  python todo.py list --pending   # only unfinished tasks
  ```

- Mark a task done/complete:

  ```bash
  python todo.py done 1
  ```

- Remove a task:

  ```bash
  python todo.py remove 1
  ```

- Edit a task:

  ```bash
  python todo.py edit 2 "Buy almond milk"
  ```

- Clear all tasks (prompted):

  ```bash
  python todo.py clear
  ```

Notes:
- Tasks are stored in `.todo.json` in the project folder.
- This script uses only the Python standard library (no extra dependencies).
