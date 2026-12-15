from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import shutil
import subprocess

from .audio import synthesize_asmr
from .creative import creative_for, seed_for


FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
)


def _font() -> str:
    return next((p for p in FONT_CANDIDATES if Path(p).exists()), FONT_CANDIDATES[0])


def finish_video(source: Path, output: Path, day: date, slot: int) -> Path:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required")
    creative = creative_for(day, slot)
    output.parent.mkdir(parents=True, exist_ok=True)
    asmr = output.with_suffix(".asmr.wav")
    synthesize_asmr(asmr, seed=seed_for(day, slot))
    safe_text = creative.overlay.replace("'", "\\'").replace(":", "\\:")
    vf = (
        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920," 
        f"drawtext=fontfile='{_font()}':text='{safe_text}':fontcolor=white:fontsize=58:" 
        "borderw=5:bordercolor=black:x=(w-text_w)/2:y=170," 
        "drawtext=fontfile='" + _font() + "':text='CHEEZIE':fontcolor=0xFFD21F:fontsize=36:" 
        "borderw=3:bordercolor=black:x=(w-text_w)/2:y=h-170"
    )
    cmd = [
        "ffmpeg", "-y", "-i", str(source), "-i", str(asmr),
        "-filter_complex", f"[0:v]{vf}[v];[1:a]volume=1.0,alimiter=limit=0.93[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-ar", "48000", "-b:a", "128k",
        "-movflags", "+faststart", "-shortest", str(output),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    manifest = output.with_suffix(".json")
    manifest.write_text(json.dumps({
        "date": day.isoformat(), "slot": slot, "overlay": creative.overlay,
        "caption": creative.caption, "seed": seed_for(day, slot), "watermark": False,
        "music_policy": "ASMR embedded; TikTok CML track attached by song_clip_id at publish time",
    }, indent=2), encoding="utf-8")
    return output


def probe(path: Path) -> dict:
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
    return json.loads(subprocess.check_output(cmd))
