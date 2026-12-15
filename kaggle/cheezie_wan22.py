"""Kaggle entrypoint. Repository files are bundled into the kernel directory before push."""
from __future__ import annotations

from datetime import date, timedelta
import base64
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import io


subprocess.run([sys.executable, "-m", "pip", "install", "-q", "git+https://github.com/huggingface/diffusers.git", "transformers", "accelerate", "sentencepiece", "imageio-ffmpeg", "PyYAML"], check=True)

# Kaggle runs the night before; outputs are for the next local publication day.
target = date.fromisoformat(os.environ.get("CHEEZIE_TARGET_DATE", (date.today() + timedelta(days=1)).isoformat()))
root = Path("/kaggle/working/cheezie")
BUNDLE_BASE64 = ""
root.mkdir(parents=True, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(base64.b64decode(BUNDLE_BASE64)), mode="r:gz") as archive:
    archive.extractall(root, filter="data")
sys.path.insert(0, str(root))

from cheezie_ultra.config import load_settings
from cheezie_ultra.wan import generate
from cheezie_ultra.finish import finish_video

settings = load_settings(root / "config" / "production.example.yml")
raw_dir = Path("/kaggle/working/wan-raw")
final_dir = Path("/kaggle/working/outputs")
raw = generate(settings, target, list(range(5)), raw_dir)
for slot, source in enumerate(raw):
    finish_video(source, final_dir / f"{target.isoformat()}-slot-{slot}.mp4", target, slot)
print(f"Generated {len(raw)} Wan 2.2 CHEEZIE videos for {target}")
