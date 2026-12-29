from fastapi import FastAPI

app = FastAPI(title="Athlete Training Dashboard")

@app.get("/")
def home():
    return {"message": "Athlete Training Dashboard API is running"}