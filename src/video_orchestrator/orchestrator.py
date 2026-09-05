"""Workflow coordinator for script, media, assembly, QA, and distribution agents."""
from __future__ import annotations

from pathlib import Path

from .assembly import AutoQa, TimelineAssembler
from .config import Settings
from .models import JobStatus, VideoJob, VideoRequest
from .providers.distribution import DistributionProvider, MockDistributionProvider
from .providers.media import MediaProvider, MockMediaProvider
from .providers.script import MockScriptProvider, ScriptProvider
from .storage import JobStore


class VideoOrchestrator:
    """Coordinates the complete AI-video workflow."""

    def __init__(
        self,
        settings: Settings | None = None,
        store: JobStore | None = None,
        script_provider: ScriptProvider | None = None,
        media_provider: MediaProvider | None = None,
        assembler: TimelineAssembler | None = None,
        qa: AutoQa | None = None,
        distribution_provider: DistributionProvider | None = None,
    ) -> None:
        self.settings = settings or Settings.from_env()
        self.store = store or JobStore()
        self.script_provider = script_provider or MockScriptProvider()
        self.media_provider = media_provider or MockMediaProvider()
        self.assembler = assembler or TimelineAssembler()
        self.qa = qa or AutoQa()
        self.distribution_provider = distribution_provider or MockDistributionProvider()

    def run(self, request: VideoRequest) -> VideoJob:
        job = self.store.save(VideoJob(request=request))
        job_dir = self._job_dir(job)
        try:
            job.script = self.script_provider.create_plan(request)
            job.status = JobStatus.SCRIPTED
            self.store.save(job)

            job.assets = self.media_provider.create_assets(request, job.script, job_dir)
            job.status = JobStatus.ASSETS_READY
            self.store.save(job)

            job.timeline = self.assembler.assemble(request, job.script, job.assets, job_dir)
            job.status = JobStatus.ASSEMBLED
            self.store.save(job)

            job.qa_report = self.qa.inspect(job.timeline)
            if not job.qa_report.passed:
                job.status = JobStatus.FAILED
                return self.store.save(job)
            job.status = JobStatus.QA_PASSED
            self.store.save(job)

            job.distribution = self.distribution_provider.publish(job)
            job.export_uri = job.distribution.get("cloud_storage")
            job.status = JobStatus.EXPORTED
            return self.store.save(job)
        except Exception:
            job.status = JobStatus.FAILED
            self.store.save(job)
            raise

    def get_job(self, job_id: str) -> VideoJob:
        return self.store.get(job_id)

    def serialize(self, job: VideoJob) -> dict[str, object]:
        return self.store.serialize(job)

    def _job_dir(self, job: VideoJob) -> Path:
        return self.settings.storage_dir / job.id
