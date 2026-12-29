async function loadPRs() {
    const response = await fetch("/api/prs");
    const prs = await response.json();
    const container = document.getElementById("prs");
    container.innerHTML = prs.map(pr => {
        const value = pr.best_weight !== null ? pr.best_weight + " lbs" : pr.best_time + "s";
        return `<div class="pr-card">
            <div class="value">${value}</div>
            <div class="name">${pr.name}</div>
            </div>`;
        }).join("");
}

async function loadGoals() {
    const response = await fetch("/api/goals");
    const goals = await response.json();
    const container = document.getElementById("goals");
    container.innerHTML = goals.map(goal => {
        const unit = goal.category === "speed" ? "s" : " lbs";
        const progress = goal.category === "speed"
            ? Math.min(100, (goal.target_value / goal.current_best) * 100)
            : Math.min(100, (goal.current_best / goal.target_value) * 100);
        return `<div class="goal">
            <strong>${goal.exercise_name}</strong>:
            ${goal.current_best}${unit} → ${goal.target_value}${unit}
            by ${goal.target_date} (${goal.days_left} days left)<br>
            Need <strong>${goal.improvement_per_week}${unit}/week</strong>
            <div class="progress-bar">
                <div class="progress-fill" style="width: ${progress}%"></div>
            </div>
        </div>`;
    }).join("");
}

async function loadExercises() {
    const response = await fetch("/api/exercises");
    const exercises = await response.json();
    const options = exercises.map(e =>
        `<option value="${e.id}">${e.name}</option>`
    ).join("");
    document.getElementById("exercise-select").innerHTML = options;
    document.getElementById("chart-select").innerHTML = options;
}

async function loadWorkouts() {
    const response = await fetch("/api/workouts");
    const workouts = await response.json();
    const container = document.getElementById("workouts");
    container.innerHTML = workouts.map(w => {
        const detail = w.weight_lbs !== null
            ? `${w.sets} x ${w.reps} @ ${w.weight_lbs} lbs`
            : `${w.sets} x ${w.time_seconds}s`; 
        const badge = w.is_test ? `<span class="test-badge">TEST</span>` : "";
        return `<div class="workout-row">
            <span>${w.date} - <strong>${w.exercise_name}</strong> ${detail} ${badge}</span>
            <button class="delete-btn" onclick="deleteWorkout(${w.id})">Delete</button>
        </div>`;
    }).join("");
}



async function deleteWorkout(id) {
    await fetch(`/api/workouts/${id}`, { method: "DELETE" });
    loadWorkouts();
    loadPRs();
    loadGoals();
}

document.getElementById("workout-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const numOrNull = (id) => {
        const value = document.getElementById(id).value;
        return value === "" ? null : Number(value);
    };

const payload = {
    exercise_id: Number(document.getElementById("exercise-select").value),
    date: document.getElementById("date-input").value,
    sets: numOrNull("sets-input"),
    reps: numOrNull("reps-input"),
    weight_lbs: numOrNull("weight-input"),
    time_seconds: numOrNull("time-input"),
    is_test: document.getElementById("test-input").checked ? 1 : 0,
};

const response = await fetch("/api/workouts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
});

const message = document.getElementById("form-message");
if (response.ok) {
    message.textContent = "Workout logged!";
    loadWorkouts();
    loadPRs();
    loadGoals();
} else {
    message.textContent = "Something went wrong - check your inputs.";
}
});

async function drawChart() {
    const exerciseId = Number(document.getElementById("chart-select").value);
    const response = await fetch("/api/workouts");
    const workouts = await response.json();

    const points = workouts
        .filter(w => w.exercise_id === exerciseId)
        .map(w => ({
            date: w.date,
            value: w.weight_lbs !== null ? w.weight_lbs : w.time_seconds,
            isTest: w.is_test,
        }))
        .filter(p => p.value !== null)
        .sort((a, b) => a.date.localeCompare(b.date));

    const canvas = document.getElementById("chart");
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (points.length === 0) {
        ctx.fillStyle = "#94a3b8";
        ctx.font = "16px Arial";
        ctx.fillText("No workouts logged for this exercise yet.", 20, 40);
        return;
    }

     const padding = 45;
  const values = points.map(p => p.value);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = (max - min) || 1;

  const xFor = (i) => padding + (i / Math.max(points.length - 1, 1)) * (canvas.width - padding * 2);
  const yFor = (v) => canvas.height - padding - ((v - min) / range) * (canvas.height - padding * 2);

  ctx.strokeStyle = "#334155";
  ctx.beginPath();
  ctx.moveTo(padding, padding);
  ctx.lineTo(padding, canvas.height - padding);
  ctx.lineTo(canvas.width - padding, canvas.height - padding);
  ctx.stroke();

  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 2;
  ctx.beginPath();
  points.forEach((p, i) => {
    const x = xFor(i), y = yFor(p.value);
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.stroke();

  points.forEach((p, i) => {
    const x = xFor(i), y = yFor(p.value);
    ctx.fillStyle = p.isTest ? "#f59e0b" : "#38bdf8";
    ctx.beginPath();
    ctx.arc(x, y, 5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#e2e8f0";
    ctx.font = "12px Arial";
    ctx.fillText(p.value, x - 12, y - 12);
    ctx.fillStyle = "#94a3b8";
    ctx.fillText(p.date.slice(5), x - 18, canvas.height - padding + 18);
  });
}

document.getElementById("chart-select").addEventListener("change", drawChart);


loadPRs();
loadGoals();
loadExercises();
loadWorkouts();