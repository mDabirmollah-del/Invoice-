"""Script and visual-prompt providers."""
from __future__ import annotations

import json

from video_orchestrator.models import Scene, ScriptPlan, VideoRequest


class ScriptProvider:
    """Interface for Claude/LLM-backed planning agents."""

    def create_plan(self, request: VideoRequest) -> ScriptPlan:
        raise NotImplementedError


class MockScriptProvider(ScriptProvider):
    """Deterministic Claude-compatible planner for local development and tests."""

    def create_plan(self, request: VideoRequest) -> ScriptPlan:
        scene_duration = round(request.duration_seconds / 5, 2)
        scenes = [
            Scene(
                index=index,
                narration=f"{request.topic}: key idea {index} for {request.audience}.",
                visual_prompt=(
                    f"Vertical cinematic scene {index} about {request.topic}, "
                    f"{request.tone} tone, rich lighting, social-video pacing"
                ),
                duration_seconds=scene_duration,
                motion_hint="fast push-in with foreground movement" if index == 1 else "smooth kinetic montage",
            )
            for index in range(1, 6)
        ]
        return ScriptPlan(
            title=f"{request.topic.title()} in {request.duration_seconds} Seconds",
            hook=f"Stop scrolling: here is why {request.topic} matters right now.",
            scenes=scenes,
            tags=[request.topic.replace(" ", "-"), request.platform, "ai-video"],
            thumbnail_prompt=f"High contrast thumbnail for {request.topic}, expressive subject, readable text",
        )


class ClaudeScriptProvider(ScriptProvider):
    """Claude API adapter placeholder with the exact JSON contract used downstream."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def create_plan(self, request: VideoRequest) -> ScriptPlan:
        raise RuntimeError(
            "ClaudeScriptProvider is intentionally not invoked in mock mode. "
            "Connect Anthropic Messages API here and parse the JSON schema: "
            f"{json.dumps({'title': '...', 'hook': '...', 'scenes': []})}"
        )
