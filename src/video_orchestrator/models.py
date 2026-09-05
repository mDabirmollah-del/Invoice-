"""Domain models for AI short-form video orchestration."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any
from uuid import uuid4


class JobStatus(StrEnum):
    """Lifecycle states for a video generation job."""

    QUEUED = "queued"
    SCRIPTED = "scripted"
    ASSETS_READY = "assets_ready"
    ASSEMBLED = "assembled"
    QA_PASSED = "qa_passed"
    EXPORTED = "exported"
    FAILED = "failed"


@dataclass(frozen=True)
class VideoRequest:
    """Input received from Telegram, WhatsApp, webhook, or the REST API."""

    topic: str
    audience: str = "general consumers"
    tone: str = "energetic"
    duration_seconds: int = 30
    language: str = "en"
    platform: str = "youtube_shorts"
    include_static_broll: bool = False


@dataclass(frozen=True)
class Scene:
    """A single generated scene with visual direction and narration."""

    index: int
    narration: str
    visual_prompt: str
    duration_seconds: float
    motion_hint: str = "dynamic camera motion"
    asset_uri: str | None = None


@dataclass(frozen=True)
class ScriptPlan:
    """Structured response from the script/visual-prompt agent."""

    title: str
    hook: str
    scenes: list[Scene]
    tags: list[str]
    thumbnail_prompt: str
    caption_style: str = "bold high-contrast lower-third captions"


@dataclass(frozen=True)
class AssetBundle:
    """Media assets produced by voice, video, and optional B-roll agents."""

    voiceover_uri: str
    scene_video_uris: list[str]
    broll_image_uris: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TimelinePlan:
    """Assembly output used by FFmpeg/Python render scripts."""

    timeline_json: Path
    rendered_video: Path
    captions_srt: Path
    beat_markers: list[float]


@dataclass(frozen=True)
class QaReport:
    """Automated quality gates before export/distribution."""

    passed: bool
    motion_score_first_3s: float
    resolution: tuple[int, int]
    bitrate_kbps: int
    issues: list[str] = field(default_factory=list)


@dataclass
class VideoJob:
    """Complete job state persisted by the orchestrator."""

    request: VideoRequest
    id: str = field(default_factory=lambda: uuid4().hex)
    status: JobStatus = JobStatus.QUEUED
    script: ScriptPlan | None = None
    assets: AssetBundle | None = None
    timeline: TimelinePlan | None = None
    qa_report: QaReport | None = None
    export_uri: str | None = None
    distribution: dict[str, Any] = field(default_factory=dict)
