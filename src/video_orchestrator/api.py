"""FastAPI app used by n8n webhook nodes, Telegram bots, and direct clients."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .models import VideoRequest
from .orchestrator import VideoOrchestrator

app = FastAPI(title="AI Video Orchestrator", version="0.1.0")
orchestrator = VideoOrchestrator()


class CreateVideoPayload(BaseModel):
    """HTTP payload for a new short-form video job."""

    topic: str = Field(min_length=3, examples=["winter HVAC maintenance tips"])
    audience: str = "general consumers"
    tone: str = "energetic"
    duration_seconds: int = Field(default=30, ge=10, le=90)
    language: str = "en"
    platform: str = "youtube_shorts"
    include_static_broll: bool = False


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/videos")
def create_video(payload: CreateVideoPayload) -> dict[str, object]:
    request = VideoRequest(**payload.model_dump())
    job = orchestrator.run(request)
    return orchestrator.serialize(job)


@app.get("/videos/{job_id}")
def get_video(job_id: str) -> dict[str, object]:
    try:
        return orchestrator.serialize(orchestrator.get_job(job_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
