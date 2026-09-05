"""Command-line entry point for local dry runs."""
from __future__ import annotations

import argparse
import json

from .models import VideoRequest
from .orchestrator import VideoOrchestrator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run an AI video orchestration job.")
    parser.add_argument("topic", help="Seed topic for the short-form video")
    parser.add_argument("--audience", default="general consumers")
    parser.add_argument("--tone", default="energetic")
    parser.add_argument("--duration-seconds", type=int, default=30)
    parser.add_argument("--language", default="en")
    parser.add_argument("--platform", default="youtube_shorts")
    parser.add_argument("--include-static-broll", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    request = VideoRequest(
        topic=args.topic,
        audience=args.audience,
        tone=args.tone,
        duration_seconds=args.duration_seconds,
        language=args.language,
        platform=args.platform,
        include_static_broll=args.include_static_broll,
    )
    orchestrator = VideoOrchestrator()
    job = orchestrator.run(request)
    print(json.dumps(orchestrator.serialize(job), indent=2))


if __name__ == "__main__":
    main()
