from fastapi import FastAPI
from env.environment import HealthcareTriageEnv
from env.models import Action

app = FastAPI(title="HealthcareTriageEnv")

@app.get("/")
def root():
    return {"status": "ok", "env": "HealthcareTriageEnv"}

@app.get("/reset/{task}")
def reset(task: str = "easy"):
    env = HealthcareTriageEnv(task=task)
    obs = env.reset()
    return obs.model_dump()

@app.get("/tasks")
def tasks():
    return {"tasks": ["easy", "medium", "hard"]}