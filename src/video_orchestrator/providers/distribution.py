"""Distribution adapters for YouTube, Buffer, GBP, and alerting."""
from __future__ import annotations

from video_orchestrator.models import VideoJob


class DistributionProvider:
    """Interface for publication/scheduling providers."""

    def publish(self, job: VideoJob) -> dict[str, str]:
        raise NotImplementedError


class MockDistributionProvider(DistributionProvider):
    """Returns deterministic publication links for development."""

    def publish(self, job: VideoJob) -> dict[str, str]:
        title_slug = (job.script.title if job.script else job.request.topic).lower().replace(" ", "-")
        return {
            "cloud_storage": f"mock://storage/{job.id}/final.mp4",
            "youtube": f"mock://youtube/{title_slug}",
            "buffer": f"mock://buffer/scheduled/{job.id}",
            "alert": f"mock://email/embed-link/{job.id}",
        }
