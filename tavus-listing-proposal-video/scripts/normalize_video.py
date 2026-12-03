#!/usr/bin/env python3
"""Uniformly retime a Tavus MP4 while preserving lip sync."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def atempo_chain(tempo: float) -> str:
    parts: list[float] = []
    while tempo < 0.5:
        parts.append(0.5)
        tempo /= 0.5
    while tempo > 2.0:
        parts.append(2.0)
        tempo /= 2.0
    parts.append(tempo)
    return ",".join(f"atempo={value:.8f}" for value in parts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--duration", type=float, default=20.0)
    parser.add_argument("--crf", type=int, default=24)
    args = parser.parse_args()

    for binary in ("ffmpeg", "ffprobe"):
        if not shutil.which(binary):
            raise SystemExit(f"{binary} is required")

    probe = json.loads(run(
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "json", str(args.input),
    ))
    source_duration = float(probe["format"]["duration"])
    video_factor = args.duration / source_duration
    audio_tempo = source_duration / args.duration

    subprocess.run([
        "ffmpeg", "-y", "-i", str(args.input),
        "-filter_complex",
        f"[0:v]setpts={video_factor:.8f}*PTS,fps=25,tpad=stop_mode=clone:stop_duration=1[v];"
        f"[0:a]{atempo_chain(audio_tempo)},apad=pad_dur=1[a]",
        "-map", "[v]", "-map", "[a]", "-t", f"{args.duration:.3f}",
        "-c:v", "libx264", "-crf", str(args.crf), "-preset", "medium",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(args.output),
    ], check=True)

    final_probe = json.loads(run(
        "ffprobe", "-v", "error", "-show_entries", "format=duration,size",
        "-of", "json", str(args.output),
    ))
    print(json.dumps(final_probe["format"], indent=2))


if __name__ == "__main__":
    main()
