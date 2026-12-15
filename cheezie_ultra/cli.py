from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from .audio import popular_commercial_tracks
from .config import load_settings
from .creative import creative_for
from .finish import finish_video, probe
from .publish import publish_instagram, publish_tiktok, tiktok_creator_info


def _day(value: str | None) -> date:
    return date.fromisoformat(value) if value else date.today()


def doctor() -> int:
    settings = load_settings()
    checks = {
        "product_image": settings.product_image.exists(),
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "automation_enabled": settings.automation_enabled,
        "publishing_dry_run": settings.publishing_dry_run,
        "kaggle_credentials": bool(os.getenv("KAGGLE_API_TOKEN") or (os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"))),
        "tiktok_credentials": bool(os.getenv("TIKTOK_ACCESS_TOKEN")),
        "instagram_credentials": bool(os.getenv("INSTAGRAM_ACCESS_TOKEN") and os.getenv("INSTAGRAM_USER_ID")),
    }
    print(json.dumps(checks, indent=2))
    return 0 if checks["product_image"] and checks["ffmpeg"] and checks["ffprobe"] else 1


def make_fixture(slot: int, output: Path) -> None:
    settings = load_settings()
    output.parent.mkdir(parents=True, exist_ok=True)
    # Local no-GPU contract test only: animate the real approved product image with a stable Ken Burns move.
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(settings.product_image), "-t", "5.1", "-r", "24",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0xF5E9CE,zoompan=z='min(zoom+0.0007,1.04)':d=122:s=1080x1920:fps=24",
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(output),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cheezie")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    fixture = sub.add_parser("make-fixture"); fixture.add_argument("--slot", type=int, required=True); fixture.add_argument("--out", type=Path, required=True)
    finish = sub.add_parser("finish"); finish.add_argument("--input", type=Path, required=True); finish.add_argument("--slot", type=int, required=True); finish.add_argument("--date"); finish.add_argument("--out", type=Path)
    audio = sub.add_parser("discover-audio"); audio.add_argument("--country", default="BE")
    publish = sub.add_parser("publish"); publish.add_argument("--platform", choices=["tiktok", "instagram"], required=True); publish.add_argument("--video", type=Path, required=True); publish.add_argument("--slot", type=int, required=True); publish.add_argument("--date"); publish.add_argument("--song-clip-id")
    sub.add_parser("tiktok-identity")
    args = parser.parse_args(argv)
    if args.command == "doctor": return doctor()
    if args.command == "make-fixture": make_fixture(args.slot, args.out); print(args.out); return 0
    if args.command == "finish":
        day = _day(args.date); out = args.out or Path("build/final") / day.isoformat() / f"slot-{args.slot}.mp4"
        finish_video(args.input, out, day, args.slot); print(json.dumps(probe(out), indent=2)); return 0
    if args.command == "discover-audio": print(json.dumps(popular_commercial_tracks(args.country), indent=2)); return 0
    if args.command == "tiktok-identity": print(json.dumps(tiktok_creator_info(), indent=2)); return 0
    if args.command == "publish":
        settings = load_settings(); day = _day(args.date); c = creative_for(day, args.slot)
        if settings.publishing_dry_run or os.getenv("CHEEZIE_PRODUCTION") != "1":
            raise RuntimeError("Publishing is fail-closed: acceptance must pass and CHEEZIE_PRODUCTION=1")
        result = publish_tiktok(args.video, c.caption, privacy=settings.raw["publishing"]["privacy_level_live"], song_clip_id=args.song_clip_id) if args.platform == "tiktok" else publish_instagram(args.video, c.caption)
        print(json.dumps(result, indent=2)); return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
