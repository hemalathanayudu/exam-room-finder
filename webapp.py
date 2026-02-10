from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)


def lookup_student(student_id):
    """Look up student in the database."""
    try:
        conn = sqlite3.connect("exam_system.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM students WHERE student_id = ?", (student_id,)
        )
        result = cursor.fetchone()
        conn.close()
        return result
    except Exception as e:
        print(f"Database error: {e}")
        return None


@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html")


@app.route("/api/lookup", methods=["POST"])
def api_lookup():
    """API endpoint: receive barcode data, return student info."""
    data = request.get_json()
    barcode = data.get("barcode", "").strip()

    if not barcode:
        return jsonify({"success": False, "message": "No barcode provided"})

    student = lookup_student(barcode)

    if student:
        return jsonify({
            "success": True,
            "student": {
                "id": student[0],
                "name": student[1],
                "department": student[2],
                "subject": student[3],
                "room": student[4],
                "seat": student[5],
                "date": student[6],
                "time": student[7],
            },
        })
    else:
        return jsonify({
            "success": False,
            "message": f"Student ID '{barcode}' not found",
        })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)