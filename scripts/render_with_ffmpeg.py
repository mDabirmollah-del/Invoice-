#!/usr/bin/env python3
"""Render helper seam for FFmpeg-based timeline assembly.

The orchestrator writes a timeline.json file that this script can consume. The
MVP prints the FFmpeg command shape instead of executing it, because real media
assets and ffmpeg filters vary by provider output.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a timeline.json with FFmpeg.")
    parser.add_argument("timeline", type=Path)
    args = parser.parse_args()
    timeline = json.loads(args.timeline.read_text(encoding="utf-8"))
    inputs = " ".join(f"-i {scene['video_uri']}" for scene in timeline["scenes"])
    print(
        "ffmpeg "
        f"{inputs} -i {timeline['voiceover']} "
        "-filter_complex '<concat scenes, captions, lut filters>' "
        "-c:v libx264 -b:v 8500k -pix_fmt yuv420p final.mp4"
    )


if __name__ == "__main__":
    main()
