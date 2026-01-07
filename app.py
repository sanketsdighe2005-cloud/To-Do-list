"""Minimal Flask front-end for the to-do CLI

Run: python app.py
Open: http://127.0.0.1:5000/
"""
from flask import Flask, request, redirect, url_for, render_template_string, jsonify
import todo

app = Flask(__name__)

INDEX_HTML = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <title>To-Do List</title>
    <style>
      :root{
        --bg: #f5f7fb; --card: #fff; --accent: #4f46e5; --muted:#6b7280;
        --success: #10b981; --danger:#ef4444; --glass: rgba(255,255,255,0.6);
      }
      *{box-sizing:border-box}
      body{font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; background:linear-gradient(180deg,var(--bg),#eef2ff); min-height:100vh; margin:0; padding:2rem}
      .container{max-width:760px;margin:0 auto}
      header{display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem}
      h1{margin:0;font-size:1.6rem;color:#111827}
      .meta{color:var(--muted);font-size:0.9rem}

      .card{background:var(--card);border-radius:12px;padding:1rem 1.25rem;box-shadow:0 6px 18px rgba(15,23,42,0.06)}
      form.add{display:flex;gap:.5rem}
      form.add input[type=text]{flex:1;padding:.6rem .75rem;border:1px solid #e6e9f2;border-radius:8px;font-size:1rem}
      form.add button{background:var(--accent);color:#fff;padding:.6rem .8rem;border:none;border-radius:8px;cursor:pointer}
      .counts{display:flex;gap:0.75rem;align-items:center;margin-top:.5rem}
      .badge{background:var(--glass);padding:.25rem .6rem;border-radius:999px;font-size:.85rem;color:var(--muted)}

      ul.tasks{list-style:none;padding:0;margin:1rem 0 0}
      li.task{display:flex;align-items:center;justify-content:space-between;padding:.6rem .75rem;border-radius:8px;border:1px solid #f0f3fb;margin-bottom:.5rem}
      li.task .left{display:flex;gap:.75rem;align-items:center}
      .title{font-size:1rem;color:#0f172a}
      .done .title{color:var(--muted);text-decoration:line-through}
      .actions{display:flex;gap:.5rem}
      .actions form{display:inline}
      button.icon{border:1px solid #e6e9f2;background:white;padding:.45rem .55rem;border-radius:8px;cursor:pointer}
      button.icon.done{background:linear-gradient(90deg,var(--success),#059669);color:white;border:none}
      button.icon.remove{border-color:rgba(239,68,68,0.1);color:var(--danger)}

      .footer{margin-top:.75rem;text-align:right}
      a.clear{color:var(--danger);text-decoration:none;font-size:.9rem}

      @media (max-width:520px){h1{font-size:1.25rem}.container{padding:0 1rem}}
    </style>
  </head>
  <body>
    <div class="container">
      <header>
        <h1>To-Do</h1>
        <div class="meta">Simple & lightweight</div>
      </header>

      <div class="card">
        <form class="add" method="post" action="/add">
          <input name="title" type="text" placeholder="Add a new task..." required autofocus />
          <button type="submit">Add</button>
        </form>

        <div class="counts">
          <div class="badge">Total: {{ total }}</div>
          <div class="badge">Pending: {{ pending }}</div>
        </div>

        <ul class="tasks">
          {% for t in tasks %}
            <li class="task {{ 'done' if t.done else '' }}">
              <div class="left">
                <div class="title">{{ t.id }}. {{ t.title }}</div>
              </div>
              <div class="actions">
                {% if not t.done %}
                  <form method="post" action="/done/{{ t.id }}">
                    <button class="icon done">Done</button>
                  </form>
                {% endif %}
                <form method="post" action="/remove/{{ t.id }}">
                  <button class="icon remove">Remove</button>
                </form>
              </div>
            </li>
          {% else %}
            <li class="task"><div class="title">No tasks — add one above</div></li>
          {% endfor %}
        </ul>

        <div class="footer"><a class="clear" href="/clear">Clear all tasks</a></div>
      </div>
    </div>
  </body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    tasks = todo.list_tasks()
    # Convert dicts to simple objects for template convenience
    class T: pass
    objs = []
    for t in tasks:
        o = T()
        o.id = t["id"]
        o.title = t["title"]
        o.done = t.get("done", False)
        objs.append(o)
    total = len(objs)
    pending = sum(1 for t in objs if not t.done)
    return render_template_string(INDEX_HTML, tasks=objs, total=total, pending=pending)

@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if title:
        todo.add_task(title)
    return redirect(url_for("index"))

@app.route("/done/<int:task_id>", methods=["POST"])
def done(task_id: int):
    todo.mark_done(task_id)
    return redirect(url_for("index"))

@app.route("/remove/<int:task_id>", methods=["POST"])
def remove(task_id: int):
    todo.remove_task(task_id)
    return redirect(url_for("index"))

@app.route("/clear", methods=["GET"])
def clear():
    todo.clear_tasks()
    return redirect(url_for("index"))

@app.route("/api/tasks", methods=["GET"])
def api_tasks():
    return jsonify(todo.list_tasks())

if __name__ == "__main__":
    # Bind to localhost only; default Flask port 5000
    app.run(host="127.0.0.1", port=5000)
