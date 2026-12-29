import sqlite3

conn = sqlite3.connect("training.db")
with open("schema.sql") as f:
    conn.executescript(f.read())
conn.commit()
conn.close()
print("Database created with tables: exercises, workouts, goals")