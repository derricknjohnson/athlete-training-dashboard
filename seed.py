import sqlite3

exercises = [
    ("Bench Press", "strength"),
    ("Squat", "strength"),
    ("Deadlift", "strength"),
    ("Power Clean", "strength"),
    ("40-Yard Dash", "speed"),
    ("10-Yard Split", "speed"),
    ("Sled Pull", "speed"),
    ("Flying 20", "speed"),
]

conn = sqlite3.connect("training.db")
cur = conn.cursor()

for name, category in exercises:
    cur.execute(
        "INSERT OR IGNORE INTO exercises (name, category) VALUES (?, ?)",
        (name, category),
    )

conn.commit()

cur.execute("SELECT id, name, category FROM exercises ORDER by id")
for row in cur.fetchall():
    print(row)


cur.execute("SELECT COUNT(*) FROM workouts")
if cur.fetchone()[0] == 0:
    sample_workouts = [
        # exercise_id, date, sets, reps, weight, time, distance, is_test
        (1, "2026-12-01", 4, 6, 225, None, None, 0),
        (1, "2026-12-08", 4, 6, 235, None, None, 0),
        (1, "2026-12-15", 4, 5, 245, None, None, 0),
        (1, "2026-12-22", 1, 1, 285, None, None, 1),
        (5, "2026-12-03", 6, 1, None, 4.72, 40, 0),
        (5, "2026-12-10", 6, 1, None, 4.68, 40, 0),
        (5, "2026-12-17", 6, 1, None, 4.64, 40, 0),
        (5, "2026-12-22", 3, 1, None, 4.58, 40, 1),
        (7, "2026-12-05", 5, 1, 90, None, 20, 0),
        (7, "2026-12-12", 5, 1, 100, None, 20, 0),
    ]
    cur.executemany(
        "INSERT INTO workouts (exercise_id, date, sets, reps, weight_lbs, " "time_seconds, distance_yards, is_test) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        sample_workouts,
    )
    conn.commit()
    print("Sample workouts added")

cur.execute("""SELECT w.date, e.name, w.sets, w.reps, w.weight_lbs, w.time_seconds, w.is_test FROM workouts w JOIN exercises e ON e.id = w.exercise_id ORDER BY w.date""")

for row in cur.fetchall():
    print(row)

cur.execute("SELECT COUNT(*) FROM goals")
if cur.fetchone()[0] == 0:
    cur.executemany(
        "INSERT INTO goals (exercise_id, target_value, target_date, created_at) "
        "VALUES (?, ?, ?, date('now'))",
        [
            (1, 315, "2027-03-01"),
            (5, 4.45, "2027-03-01"),
        ],
    )
    conn.commit()
    print("Sample goals added")
conn.close()