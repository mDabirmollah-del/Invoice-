"""Simple in-memory job repository for the MVP."""
from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any

from .models import VideoJob


class JobStore:
    """Stores workflow state for API and n8n polling callbacks.

    Production deployments can replace this with Redis, PostgreSQL, or n8n's
    built-in execution storage without changing the orchestrator interface.
    """

    def __init__(self) -> None:
        self._jobs: dict[str, VideoJob] = {}

    def save(self, job: VideoJob) -> VideoJob:
        self._jobs[job.id] = job
        return job

    def get(self, job_id: str) -> VideoJob:
        if job_id not in self._jobs:
            raise KeyError(f"Unknown job id: {job_id}")
        return self._jobs[job_id]

    def serialize(self, job: VideoJob) -> dict[str, Any]:
        return _to_jsonable(job)


def _to_jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return {key: _to_jsonable(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {key: _to_jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_to_jsonable(item) for item in value]
    if hasattr(value, "value"):
        return value.value
    if hasattr(value, "as_posix"):
        return value.as_posix()
    return value
