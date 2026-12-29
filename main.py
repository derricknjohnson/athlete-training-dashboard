import sqlite3
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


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

@app.delete("/api/workouts/{workout_id}")
def delete_workout(workout_id: int):
    conn = get_db()
    cur = conn.execute("DELETE FROM workouts WHERE id = ?", (workout_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Workout not found")
    return {"message": "Workout deleted"}

@app.get("/api/prs")
def get_prs():
    conn = get_db()
    rows = conn.execute("""SELECT e.name, e.category, MAX(w.weight_lbs) AS best_weight, MIN(w.time_seconds) AS best_time FROM workouts w JOIN exercises e ON e.id = w.exercise_id GROUP BY e.id""").fetchall()
    conn.close()
    return [dict(row) for row in rows]

class GoalCreate(BaseModel):
    exercise_id: int
    target_value: float
    target_date: str

@app.post("/api/goals", status_code=201)
def create_goal(goal: GoalCreate):
    conn = get_db()
    exercise = conn.execute(
        "SELECT id FROM exercises WHERE id = ?", (goal.exercise_id,)).fetchone()
    if exercise is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Exercise not found")
    cur = conn.execute(
        "INSERT INTO goals (exercise_id, target_value, target_date, created_at) " "VALUES (?,?, ?, date('now'))",
        (goal.exercise_id, goal.target_value, goal.target_date),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "message": "Goal created"}

from datetime import date

@app.get("/api/goals")
def list_goals():
    conn = get_db()
    goals = conn.execute("""SELECT g.*, e.name AS exercise_name, e.category FROM goals g JOIN exercises e ON e.id = g.exercise_id""").fetchall()

    results = []
    for goal in goals:
        if goal["category"] == "speed":
            row = conn.execute(
                "SELECT MIN(time_seconds) AS best FROM workouts WHERE exercise_id = ?",(goal["exercise_id"],),).fetchone()
        else:
            row = conn.execute("SELECT MAX(weight_lbs) AS best FROM workouts WHERE exercise_id = ?",(goal["exercise_id"],),).fetchone()

        current_best = row["best"]
        target = goal["target_value"]
        days_left = (date.fromisoformat(goal["target_date"]) - date.today()).days
        weeks_left = max(days_left / 7, 0.1)

        if current_best is None:
            per_week = None
        else:
            per_week = round(abs(target - current_best) / weeks_left, 3)

        results.append({
            "id": goal["id"],
            "exercise_name": goal["exercise_name"],
            "category": goal["category"],
            "current_best": current_best,
            "target_value": target,
            "target_date": goal["target_date"],
            "days_left": days_left,
            "improvement_per_week": per_week,
        })

    conn.close()
    return results

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/dashboard")
def dashboard():
    return FileResponse("static/index.html")