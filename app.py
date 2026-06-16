from flask import Flask, request, redirect, render_template_string
import sqlite3

app = Flask(__name__)

# Create database
conn = sqlite3.connect("workers.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker TEXT,
    month TEXT,
    tasks INTEGER,
    score INTEGER
)
""")
conn.close()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Worker Review System</title>
    <style>
        body{
            font-family: Arial;
            margin:40px;
        }
        table{
            border-collapse: collapse;
            width:100%;
        }
        th,td{
            border:1px solid #ccc;
            padding:8px;
        }
        form{
            margin-bottom:20px;
        }
    </style>
</head>
<body>

<h2>Monthly Worker Progress Review</h2>

<form method="POST">

    <input type="text"
           name="worker"
           placeholder="Worker Name"
           required>

    <input type="month"
           name="month"
           required>

    <input type="number"
           name="tasks"
           placeholder="Tasks Completed"
           required>

    <input type="number"
           name="score"
           placeholder="Score (1-10)"
           min="1"
           max="10"
           required>

    <button type="submit">
        Save Review
    </button>

</form>

<h3>Reviews</h3>

<table>
<tr>
    <th>Worker</th>
    <th>Month</th>
    <th>Tasks</th>
    <th>Score</th>
</tr>

{% for row in reviews %}
<tr>
    <td>{{ row[1] }}</td>
    <td>{{ row[2] }}</td>
    <td>{{ row[3] }}</td>
    <td>{{ row[4] }}</td>
</tr>
{% endfor %}
</table>

<h3>Average Score: {{ avg_score }}</h3>

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        worker = request.form["worker"]
        month = request.form["month"]
        tasks = request.form["tasks"]
        score = request.form["score"]

        conn = sqlite3.connect("workers.db")
        conn.execute(
            "INSERT INTO reviews(worker,month,tasks,score) VALUES(?,?,?,?)",
            (worker, month, tasks, score)
        )
        conn.commit()
        conn.close()

        return redirect("/")

    conn = sqlite3.connect("workers.db")

    reviews = conn.execute(
        "SELECT * FROM reviews ORDER BY month DESC"
    ).fetchall()

    result = conn.execute(
        "SELECT AVG(score) FROM reviews"
    ).fetchone()

    avg_score = round(result[0], 2) if result[0] else 0

    conn.close()

    return render_template_string(
        HTML,
        reviews=reviews,
        avg_score=avg_score
    )

if __name__ == "__main__":
    app.run(debug=True)