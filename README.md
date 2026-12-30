# Athlete Training Dashboard

A full-stack web app for logging workouts, tracking personal records,
and planning the weekly improvement needed to hit training goals by a
target date. Built by a former college running back who wanted speed
work (40-yard dash, sled pulls) and strength work (bench, squat) in
one place, with test days tracked separately from training days.

**Live demo:** https://athlete-training-dashboard.onrender.com
(free tier — first load may take ~a minute to wake up)

![Athlete Training Dashboard](docs/screenshot-dashboard.png)
![Progress chart](docs/screenshot-chart.png)

## Features

- **Workout logging** — strength (sets/reps/weight) and speed
  (time/distance) in one form, with a test-day flag for max attempts
- **Personal records** — best weight per strength lift and best time
  per speed drill, computed with SQL aggregates
- **Goals & plan calculator** — set a target value and date; the app
  calculates the improvement per week required to get there
- **Progress charts** — hand-drawn canvas line charts per exercise,
  with test-day results highlighted
- **Full CRUD** — create and delete workouts through the UI, with
  validation and proper HTTP status codes (201/404/422)

## Tech Stack

- **Backend:** Python, FastAPI, SQLite (SQL with foreign keys,
  JOINs, GROUP BY aggregates)
- **Frontend:** HTML, CSS, vanilla JavaScript (fetch API, canvas)
- **Validation:** Pydantic models on every write endpoint
- **Deployment:** Render

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/exercises` | List exercises |
| GET | `/api/workouts` | List workouts with exercise names |
| POST | `/api/workouts` | Log a workout (validated) |
| DELETE | `/api/workouts/{id}` | Delete a workout |
| GET | `/api/prs` | Personal records per exercise |
| GET | `/api/goals` | Goals with weekly improvement plan |
| POST | `/api/goals` | Create a goal |

Interactive docs available at `/docs`.

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
python init_db.py
python seed.py
python -m uvicorn main:app --reload
```

Then open http://127.0.0.1:8000

## Design Notes

- One `workouts` table handles both strength and speed sessions via optional columns (`weight_lbs` vs `time_seconds`), instead of splitting into two tables.
- Seed scripts are idempotent — safe to run repeatedly without duplicating data.
- The plan calculator knows direction matters: strength goals use MAX weight, speed goals use MIN time.

## Roadmap

- Edit/update workouts (PUT)
- User accounts
- PostgreSQL for persistent hosted data

Built by Derrick Johnson — https://github.com/derricknjohnson