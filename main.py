from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(title="Exercise Tracker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

workouts_db = []
goals_db = []

class Exercise(BaseModel):
    name: str
    sets: int
    reps: int
    weight: Optional[float] = 0

class WorkoutIn(BaseModel):
    title: str
    exercises: List[Exercise]

class Workout(BaseModel):
    id: str
    title: str
    exercises: List[Exercise]
    date: str

class GoalIn(BaseModel):
    title: str
    target: str
    target_date: str

class Goal(BaseModel):
    id: str
    title: str
    target: str
    target_date: str
    done: bool = False

@app.get("/")
def root():
    return {"status": "Exercise Tracker API running"}

@app.get("/workouts", response_model=List[Workout])
def get_workouts():
    return workouts_db

@app.post("/workouts", response_model=Workout)
def add_workout(body: WorkoutIn):
    w = Workout(
        id=str(uuid.uuid4()),
        title=body.title,
        exercises=body.exercises,
        date=datetime.now().strftime("%d %b %Y, %I:%M %p")
    )
    workouts_db.append(w.dict())
    return w

@app.delete("/workouts/{wid}")
def delete_workout(wid: str):
    global workouts_db
    workouts_db = [w for w in workouts_db if w["id"] != wid]
    return {"message": "deleted"}

@app.get("/goals", response_model=List[Goal])
def get_goals():
    return goals_db

@app.post("/goals", response_model=Goal)
def add_goal(body: GoalIn):
    g = Goal(
        id=str(uuid.uuid4()),
        title=body.title,
        target=body.target,
        target_date=body.target_date
    )
    goals_db.append(g.dict())
    return g

@app.patch("/goals/{gid}/done")
def mark_done(gid: str):
    for g in goals_db:
        if g["id"] == gid:
            g["done"] = True
            return g
    raise HTTPException(404, "Goal not found")

@app.delete("/goals/{gid}")
def delete_goal(gid: str):
    global goals_db
    goals_db = [g for g in goals_db if g["id"] != gid]
    return {"message": "deleted"}

@app.get("/stats")
def get_stats():
    return {
        "total_workouts": len(workouts_db),
        "total_exercises": sum(len(w["exercises"]) for w in workouts_db),
        "total_sets": sum(e["sets"] for w in workouts_db for e in w["exercises"]),
        "total_goals": len(goals_db),
        "goals_done": sum(1 for g in goals_db if g["done"]),
    }