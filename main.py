import sqlite3
from fastapi import FastAPI
app = FastAPI(title="Athlete Training Dashboard")

def get_db():
    conn = sqlite3.connect("training.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/")
def home():
    return {"message": "Athlete Training Dashboard API is running"}

@app.get("/api/exercises")
def list_exercises():
    conn = get_db()
    rows = conn.execute("SELECT * FROM exercises ORDER BY id").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/api/workouts")
def list_workouts():
    conn = get_db()
    rows = conn.execute("""SELECT w.*, e.name AS exercise_name, e.category FROM workouts w JOIN exercises e ON e.id = w.exercise_id ORDER BY w.date DESC""").fetchall()
    conn.close()
    return [dict(row) for row in rows]

from typing import Optional
from fastapi import HTTPException
from pydantic import BaseModel

class WorkoutCreate(BaseModel):
    exercise_id: int
    date: str
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight_lbs: Optional[float] = None
    time_seconds: Optional[float] = None
    distance_yards: Optional[float] = None
    is_test: int = 0
    notes: Optional[str] = None

@app.post("/api/workouts", status_code=201)
def create_workout(workout: WorkoutCreate):
    conn = get_db()
    exercise = conn.execute(
        "SELECT id FROM exercises WHERE id = ?", (workout.exercise_id,)).fetchone()
    if exercise is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Exercise not found")

    cur = conn.execute(
        "INSERT INTO workouts (exercise_id, date, sets, reps, weight_lbs, " "time_seconds, distance_yards, is_test, notes) " "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            workout.exercise_id,
            workout.date,
            workout.sets,
            workout.reps,
            workout.weight_lbs,
            workout.time_seconds,
            workout.distance_yards,
            workout.is_test,
            workout.notes,
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "message": "Workout created"}