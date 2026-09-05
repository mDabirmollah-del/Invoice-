from pathlib import Path

from video_orchestrator.config import Settings
from video_orchestrator.models import JobStatus, VideoRequest
from video_orchestrator.orchestrator import VideoOrchestrator


def test_orchestrator_exports_mock_job(tmp_path: Path) -> None:
    orchestrator = VideoOrchestrator(settings=Settings(storage_dir=tmp_path))

    job = orchestrator.run(
        VideoRequest(
            topic="local bakery grand opening",
            audience="nearby families",
            duration_seconds=25,
            include_static_broll=True,
        )
    )

    assert job.status == JobStatus.EXPORTED
    assert job.script is not None
    assert len(job.script.scenes) == 5
    assert job.assets is not None
    assert len(job.assets.scene_video_uris) == 5
    assert job.assets.broll_image_uris
    assert job.timeline is not None
    assert job.timeline.timeline_json.exists()
    assert job.qa_report is not None
    assert job.qa_report.passed
    assert job.export_uri == f"mock://storage/{job.id}/final.mp4"


def test_serialized_job_is_json_ready(tmp_path: Path) -> None:
    orchestrator = VideoOrchestrator(settings=Settings(storage_dir=tmp_path))
    job = orchestrator.run(VideoRequest(topic="summer plumbing checklist"))

    payload = orchestrator.serialize(job)

    assert payload["status"] == "exported"
    assert isinstance(payload["timeline"]["timeline_json"], str)
    assert payload["qa_report"]["resolution"] == [1080, 1920] or payload["qa_report"]["resolution"] == (1080, 1920)
