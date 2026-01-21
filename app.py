from flask import Flask, request, redirect, render_template_string
import sqlite3

app = Flask(__name__)

# Создаём базу
def init_db():
    with sqlite3.connect("words.db") as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY,
            ru TEXT,
            fr TEXT,
            pron TEXT
        )
        """)

init_db()

# Главная страница
@app.route("/")
def index():
    with sqlite3.connect("words.db") as conn:
        words = conn.execute("SELECT id, ru, fr, pron FROM words ORDER BY id").fetchall()

    html = """
    <h1>Мой французский словарь</h1>

    <form method="POST" action="/add">
        Русский: <input name="ru">
        Французский: <input name="fr">
        Произношение: <input name="pron">
        <button>Добавить</button>
    </form>

    <form method="POST" action="/delete">
        Удалить по № (через запятую): 
        <input name="id" placeholder="например: 2,5,7">
        <button>Удалить</button>
    </form>

    <table border=1>
    <tr><th>№</th><th>Русский</th><th>Французский</th><th>Произношение</th></tr>
    {% for w in words %}
    <tr>
        <td>{{ loop.index }}</td>
        <td>{{w[1]}}</td>
        <td>{{w[2]}}</td>
        <td>{{w[3]}}</td>
    </tr>
    {% endfor %}
    </table>
    """

    return render_template_string(html, words=words)


@app.route("/add", methods=["POST"])
def add():
    ru = request.form["ru"]
    fr = request.form["fr"]
    pron = request.form["pron"]

    with sqlite3.connect("words.db") as conn:
        conn.execute("INSERT INTO words (ru, fr, pron) VALUES (?, ?, ?)", (ru, fr, pron))

    return redirect("/")
    
@app.route("/delete", methods=["POST"])
def delete():
    nums = request.form["id"]

    nums = [int(n.strip()) for n in nums.split(",") if n.strip().isdigit()]

    with sqlite3.connect("words.db") as conn:
        words = conn.execute("SELECT id FROM words ORDER BY id").fetchall()

        # превращаем 1,2,3… в настоящие id
        for n in nums:
            if 1 <= n <= len(words):
                real_id = words[n-1][0]
                conn.execute("DELETE FROM words WHERE id = ?", (real_id,))

    return redirect("/")

app.run(debug=True)
