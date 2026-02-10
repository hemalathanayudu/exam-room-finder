import sqlite3


def create_database():
    """Create the exam database and populate it with sample students."""

    conn = sqlite3.connect("exam_system.db")
    cursor = conn.cursor()

    # ── Create the students table ──
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT,
            exam_subject TEXT,
            room_number TEXT,
            seat_number TEXT,
            exam_date TEXT,
            exam_time TEXT
        )
    """
    )

    # ── Sample student data ──
    students = [
        (
            "STU001",
            "Hema",
            "Computer Science",
            "Data Structures & Algorithms",
            "Hall A - Room 201",
            "Seat 14",
            "2026-03-15",
            "09:00 AM",
        ),
        (
            "STU002",
            "Arup Reddy",
            "Computer Science",
            "Operating Systems",
            "Hall B - Room 105",
            "Seat 7",
            "2026-03-15",
            "09:00 AM",
        ),
        (
            "STU003",
            "Ira Reddy",
            "Engineering",
            "Thermodynamics",
            "Hall C - Room 310",
            "Seat 22",
            "2026-03-15",
            "11:00 AM",
        ),
        (
            "STU004",
            "Fatima Noor",
            "Business",
            "Marketing 101",
            "Hall A - Room 102",
            "Seat 3",
            "2026-03-16",
            "09:00 AM",
        ),
        (
            "STU005",
            "Sreelekha",
            "Medicine",
            "Anatomy II",
            "Hall D - Room 401",
            "Seat 31",
            "2026-03-16",
            "02:00 PM",
        ),
        (
            "STU006",
            "Lucky",
            "Computer Science",
            "Artificial Intelligence",
            "Hall B - Room 210",
            "Seat 19",
            "2026-03-15",
            "02:00 PM",
        ),
        (
            "STU007",
            "Rohith",
            "Engineering",
            "Circuit Analysis",
            "Hall C - Room 305",
            "Seat 8",
            "2026-03-16",
            "09:00 AM",
        ),
        (
            "STU008",
            "Nadia Sharif",
            "Business",
            "Accounting Principles",
            "Hall A - Room 110",
            "Seat 25",
            "2026-03-16",
            "11:00 AM",
        ),
        (
            "STU009",
            "Khalid Raza",
            "Computer Science",
            "Database Management",
            "Hall B - Room 108",
            "Seat 11",
            "2026-03-15",
            "11:00 AM",
        ),
        (
            "STU010",
            "Amina Youssef",
            "Engineering",
            "Fluid Mechanics",
            "Hall C - Room 302",
            "Seat 5",
            "2026-03-16",
            "11:00 AM",
        ),
    ]

    cursor.executemany(
        "INSERT OR REPLACE INTO students VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        students,
    )

    conn.commit()
    conn.close()
    print("=" * 50)
    print("✅ Database created successfully!")
    print(f"📊 {len(students)} students added to exam_system.db")
    print("=" * 50)


if __name__ == "__main__":
    create_database()