CREATE TABLE IF NOT EXISTS exercises (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workouts (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    date TEXT NOT NULL,
    sets INTEGER,
    reps INTEGER,
    weight_lbs REAL,
    time_seconds REAL,
    distance_yards REAL,
    is_test INTEGER NOT NULL DEFAULT 0,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    target_value REAL NOT NULL,
    target_date TEXT NOT NULL,
    created_at TEXT NOT NULL
);