from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# -------------------------
# DATABASE INITIALIZATION
# -------------------------

def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        python INTEGER,
        maths INTEGER,
        ai INTEGER,
        english INTEGER,
        ds INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()


# -------------------------
# GPA CALCULATION
# -------------------------

def calculate_gpa(python, maths, ai, english, ds):

    total = python + maths + ai + english + ds
    avg = total / 5
    gpa = round(avg / 10, 2)

    return gpa


# -------------------------
# HOME PAGE
# -------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# ADD STUDENT
# -------------------------

@app.route("/add", methods=["GET","POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        python = int(request.form["python"])
        maths = int(request.form["maths"])
        ai = int(request.form["ai"])
        english = int(request.form["english"])
        ds = int(request.form["ds"])

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO students(name,python,maths,ai,english,ds)
        VALUES(?,?,?,?,?,?)
        """,(name,python,maths,ai,english,ds))

        conn.commit()
        conn.close()

        return redirect("/report")

    return render_template("add_student.html")


# -------------------------
# REPORT + SEARCH
# -------------------------

@app.route("/report", methods=["GET","POST"])
def report():

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    if request.method == "POST":
        search = request.form["search"]

        cur.execute(
            "SELECT * FROM students WHERE name LIKE ? ORDER BY name ASC",
            ('%' + search + '%',)
        )

    else:
        cur.execute("SELECT * FROM students ORDER BY name ASC")

    data = cur.fetchall()

    conn.close()

    students = []

    for s in data:

        gpa = calculate_gpa(
            s[2],  # python
            s[3],  # maths
            s[4],  # ai
            s[5],  # english
            s[6]   # ds
        )

        students.append((s, gpa))

    return render_template("report.html", students=students)


# -------------------------
# DELETE STUDENT
# -------------------------

@app.route("/delete/<int:id>")
def delete_student(id):

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/report")


# -------------------------
# RUN APPLICATION
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)