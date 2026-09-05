"""Voice, video, and optional B-roll providers."""
from __future__ import annotations

from pathlib import Path

from video_orchestrator.models import AssetBundle, ScriptPlan, VideoRequest


class MediaProvider:
    """Interface for parallel media generation agents."""

    def create_assets(self, request: VideoRequest, script: ScriptPlan, job_dir: Path) -> AssetBundle:
        raise NotImplementedError


class MockMediaProvider(MediaProvider):
    """Creates local placeholder assets so the full workflow is testable offline."""

    def create_assets(self, request: VideoRequest, script: ScriptPlan, job_dir: Path) -> AssetBundle:
        job_dir.mkdir(parents=True, exist_ok=True)
        voiceover = job_dir / "voiceover.mp3"
        voiceover.write_text("mock elevenlabs voiceover placeholder\n", encoding="utf-8")

        scene_uris: list[str] = []
        for scene in script.scenes:
            scene_path = job_dir / f"scene_{scene.index:02d}.mp4"
            scene_path.write_text(scene.visual_prompt + "\n", encoding="utf-8")
            scene_uris.append(scene_path.as_posix())

        broll_uris: list[str] = []
        if request.include_static_broll:
            broll_path = job_dir / "broll_01.png"
            broll_path.write_text(script.thumbnail_prompt + "\n", encoding="utf-8")
            broll_uris.append(broll_path.as_posix())

        return AssetBundle(
            voiceover_uri=voiceover.as_posix(),
            scene_video_uris=scene_uris,
            broll_image_uris=broll_uris,
        )


class ApiMediaProvider(MediaProvider):
    """Adapter seam for ElevenLabs, Runway ML, and DALL-E/OpenAI APIs."""

    def __init__(self, elevenlabs_key: str, runway_key: str, openai_key: str | None = None) -> None:
        self.elevenlabs_key = elevenlabs_key
        self.runway_key = runway_key
        self.openai_key = openai_key

    def create_assets(self, request: VideoRequest, script: ScriptPlan, job_dir: Path) -> AssetBundle:
        raise RuntimeError(
            "ApiMediaProvider requires provider-specific HTTP implementations. "
            "Use MockMediaProvider locally, then wire ElevenLabs, Runway ML, and DALL-E calls here."
        )
