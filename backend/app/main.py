"""FastAPI app. Serves mock data and runs the expert system. No live network access of any kind."""
from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .engine import InferenceEngine, UnknownGoalError
from .knowledge_base import KnowledgeBase
from .store import load_incidents

kb = KnowledgeBase()
engine = InferenceEngine(kb)

app = FastAPI(title="Cybersecurity Troubleshooting Expert System", version="1.0.0")

origins = os.getenv("CORS_ORIGINS", "http://localhost:8081,http://127.0.0.1:8081,http://localhost:19006").split(",")
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in origins], allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


class DiagnoseRequest(BaseModel):
    incident_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,40}$")
    goal: str = Field(pattern=r"^[a-z0-9_]{1,40}$")


@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "mock-data-only", "rules": len(kb.rules)}


@app.get("/api/incidents")
def list_incidents():
    return [{"id": i["id"], "title": i["title"], "host": i["host"], "description": i["description"],
             "suggested_hypothesis": i["suggested_hypothesis"], "event_count": len(i["logs"])}
            for i in load_incidents().values()]


@app.get("/api/incidents/{incident_id}/logs")
def incident_logs(incident_id: str, limit: int = Query(500, ge=1, le=2000)):
    incident = load_incidents().get(incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    return incident["logs"][:limit]


@app.get("/api/goals")
def list_goals():
    return [{"id": k, "label": g["label"], "severity": g["severity"], "description": g["description"], "mitre": g.get("mitre", [])}
            for k, g in kb.goals.items()]


@app.post("/api/diagnose")
def diagnose(req: DiagnoseRequest):
    incident = load_incidents().get(req.incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    try:
        result = engine.diagnose(req.goal, incident["logs"])
    except UnknownGoalError:
        raise HTTPException(400, "Unknown hypothesis")
    return {"incident_id": req.incident_id, **result}
