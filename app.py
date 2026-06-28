from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        student_id TEXT,
        name TEXT,
        subject TEXT,
        date TEXT,
        status TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS medical_requests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        reason TEXT,
        file_name TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- GET STUDENT DATA ----------------
@app.route("/get/<student_id>")
def get_student(student_id):

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # Check student exists
    cur.execute("SELECT DISTINCT name FROM students WHERE student_id=?", (student_id,))
    name_row = cur.fetchone()

    if not name_row:
        conn.close()
        return jsonify({"status": "not_found"})

    student_name = name_row[0]

    # Subject-wise attendance
    cur.execute("""
        SELECT subject,
        SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END),
        COUNT(*)
        FROM students
        WHERE student_id=?
        GROUP BY subject
    """, (student_id,))

    subjects = cur.fetchall()

    subject_data = {}
    total_present = 0
    total_classes = 0

    for sub in subjects:
        subject = sub[0]
        present = sub[1]
        total = sub[2]

        percentage = round((present/total)*100, 2)

        subject_data[subject] = percentage

        total_present += present
        total_classes += total

    total_percentage = round((total_present/total_classes)*100, 2)

    # Medical request
    cur.execute("""
        SELECT reason, file_name, status
        FROM medical_requests
        WHERE student_id=?
        ORDER BY id DESC
        LIMIT 1
    """, (student_id,))

    req = cur.fetchone()
    conn.close()

    response = {
        "student_name": student_name,
        "attendance": total_percentage,
        "subjects": subject_data
    }

    if req:
        response["reason"] = req[0]
        response["file"] = req[1]
        response["request_status"] = req[2]
    else:
        response["request_status"] = "none"

    return jsonify(response)

# ---------------- SUBMIT MEDICAL ----------------
@app.route("/submit", methods=["POST"])
def submit():

    student_id = request.form["student_id"]
    reason = request.form["reason"]
    file = request.files["file"]

    if not os.path.exists("static/uploads"):
        os.makedirs("static/uploads")

    filepath = os.path.join("static/uploads", file.filename)
    file.save(filepath)

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO medical_requests(student_id, reason, file_name, status)
        VALUES (?, ?, ?, ?)
    """, (student_id, reason, file.filename, "pending"))

    conn.commit()
    conn.close()

    return "Request Submitted Successfully"

# ---------------- APPROVE ----------------
@app.route("/approve/<student_id>")
def approve(student_id):

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
        UPDATE medical_requests
        SET status='approved'
        WHERE student_id=?
    """, (student_id,))

    conn.commit()
    conn.close()

    return "Approved"

# ---------------- REJECT ----------------
@app.route("/reject/<student_id>")
def reject(student_id):

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
        UPDATE medical_requests
        SET status='rejected'
        WHERE student_id=?
    """, (student_id,))

    conn.commit()
    conn.close()

    return "Rejected"

if __name__ == "__main__":
    app.run(debug=True)