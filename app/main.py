"""Flask alkalmazás: REST API és egyszerű webes felület."""
import os

from flask import Flask, jsonify, request

from app.tasks import TaskNotFound, TaskStore, ValidationError

PAGE = """<!doctype html>
<html lang="hu">
<head>
<meta charset="utf-8">
<title>Feladatkezelő</title>
<style>
 body{font-family:sans-serif;max-width:600px;margin:2em auto;padding:0 1em}
 li{margin:.4em 0} .done{text-decoration:line-through;color:#888}
 input,select,button{padding:.4em;margin-right:.3em}
</style>
</head>
<body>
<h1>Feladatkezelő</h1>
<div>
 <input id="title" placeholder="Új feladat" maxlength="100">
 <select id="prio">
  <option value="alacsony">alacsony</option>
  <option value="közepes" selected>közepes</option>
  <option value="magas">magas</option>
 </select>
 <button onclick="add()">Hozzáad</button>
</div>
<p id="msg" style="color:#b00"></p>
<ul id="list"></ul>
<p id="stats"></p>
<script>
async function load(){
  const tasks = await (await fetch('/api/tasks')).json();
  document.getElementById('list').innerHTML = tasks.map(t =>
    '<li class="'+(t.done?'done':'')+'">['+t.priority+'] '+
    t.title.replace(/</g,'&lt;')+' '+
    (t.done?'':'<button onclick="done('+t.id+')">Kész</button>')+
    '<button onclick="del('+t.id+')">Törlés</button></li>').join('');
  const s = await (await fetch('/api/stats')).json();
  document.getElementById('stats').textContent =
    'Összes: '+s.total+' | Kész: '+s.done+' | Nyitott: '+s.open+
    ' | Teljesítés: '+s.completion_percent+'%';
}
async function add(){
  const r = await fetch('/api/tasks',{method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({title:document.getElementById('title').value,
                         priority:document.getElementById('prio').value})});
  const d = await r.json();
  document.getElementById('msg').textContent = r.ok ? '' : d.error;
  if(r.ok) document.getElementById('title').value='';
  load();
}
async function done(id){await fetch('/api/tasks/'+id+'/done',{method:'POST'});load();}
async function del(id){await fetch('/api/tasks/'+id,{method:'DELETE'});load();}
load();
</script>
</body>
</html>
"""


def create_app():
    app = Flask(__name__)
    app.json.ensure_ascii = False
    store = TaskStore()

    @app.get("/")
    def index():
        return PAGE

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/version")
    def version():
        return jsonify(version=os.environ.get("APP_VERSION", "dev"))

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(store.list())

    @app.post("/api/tasks")
    def add_task():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Érvénytelen JSON bemenet."), 400
        try:
            task = store.add(data.get("title"), data.get("priority", "közepes"))
        except ValidationError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(task), 201

    @app.post("/api/tasks/<int:task_id>/done")
    def complete_task(task_id):
        try:
            return jsonify(store.complete(task_id))
        except TaskNotFound:
            return jsonify(error="A feladat nem található."), 404

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        try:
            store.delete(task_id)
        except TaskNotFound:
            return jsonify(error="A feladat nem található."), 404
        return "", 204

    @app.get("/api/stats")
    def stats():
        return jsonify(store.stats())

    return app


app = create_app()
