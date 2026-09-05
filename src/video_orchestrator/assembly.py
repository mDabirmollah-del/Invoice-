"""Timeline assembly and automated QA utilities."""
from __future__ import annotations

import json
from pathlib import Path

from .models import AssetBundle, QaReport, ScriptPlan, TimelinePlan, VideoRequest


class TimelineAssembler:
    """Builds render metadata for FFmpeg/Python timeline assembly."""

    def assemble(
        self,
        request: VideoRequest,
        script: ScriptPlan,
        assets: AssetBundle,
        job_dir: Path,
    ) -> TimelinePlan:
        job_dir.mkdir(parents=True, exist_ok=True)
        beat_markers = self._estimate_beat_markers(request.duration_seconds)
        captions = self._write_captions(script, job_dir)
        rendered_video = job_dir / "final.mp4"
        timeline_path = job_dir / "timeline.json"

        payload = {
            "format": "vertical_9_16",
            "resolution": [1080, 1920],
            "fps": 30,
            "voiceover": assets.voiceover_uri,
            "lut_filter": "eq=contrast=1.08:saturation=1.15",
            "caption_style": script.caption_style,
            "beat_markers": beat_markers,
            "scenes": [
                {
                    "index": scene.index,
                    "video_uri": assets.scene_video_uris[scene.index - 1],
                    "duration_seconds": scene.duration_seconds,
                    "caption": scene.narration,
                    "motion_hint": scene.motion_hint,
                }
                for scene in script.scenes
            ],
        }
        timeline_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        rendered_video.write_text("mock rendered video placeholder\n", encoding="utf-8")
        return TimelinePlan(
            timeline_json=timeline_path,
            rendered_video=rendered_video,
            captions_srt=captions,
            beat_markers=beat_markers,
        )

    def _estimate_beat_markers(self, duration_seconds: int) -> list[float]:
        return [round(marker, 2) for marker in _frange(0.0, float(duration_seconds), 1.5)]

    def _write_captions(self, script: ScriptPlan, job_dir: Path) -> Path:
        caption_path = job_dir / "captions.srt"
        cursor = 0.0
        blocks = []
        for scene in script.scenes:
            start = _format_srt_time(cursor)
            cursor += scene.duration_seconds
            end = _format_srt_time(cursor)
            blocks.append(f"{scene.index}\n{start} --> {end}\n{scene.narration}\n")
        caption_path.write_text("\n".join(blocks), encoding="utf-8")
        return caption_path


class AutoQa:
    """Automated checks before export and scheduling."""

    def inspect(self, timeline: TimelinePlan) -> QaReport:
        # In production this should call ffprobe and optical-flow/motion metrics.
        # The MVP keeps deterministic thresholds so n8n can gate the workflow.
        motion_score = 0.82 if timeline.beat_markers else 0.0
        resolution = (1080, 1920)
        bitrate = 8500
        issues: list[str] = []
        if motion_score < 0.55:
            issues.append("First 3 seconds do not have enough motion for a strong hook.")
        if resolution != (1080, 1920):
            issues.append("Video is not vertical 1080x1920.")
        if bitrate < 5000:
            issues.append("Bitrate is below the recommended short-form export threshold.")
        return QaReport(
            passed=not issues,
            motion_score_first_3s=motion_score,
            resolution=resolution,
            bitrate_kbps=bitrate,
            issues=issues,
        )


def _frange(start: float, stop: float, step: float) -> list[float]:
    values: list[float] = []
    current = start
    while current < stop:
        values.append(current)
        current += step
    return values


def _format_srt_time(seconds: float) -> str:
    millis = int(round((seconds - int(seconds)) * 1000))
    whole = int(seconds)
    hours, remainder = divmod(whole, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
