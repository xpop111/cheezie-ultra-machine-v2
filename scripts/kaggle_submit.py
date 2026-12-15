from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
KERNEL = ROOT / "kaggle"


def main() -> int:
    kernel_id = os.environ.get("KAGGLE_KERNEL_ID", "").strip()
    if not kernel_id or "/" not in kernel_id:
        raise RuntimeError("KAGGLE_KERNEL_ID must be owner/slug")
    metadata_path = KERNEL / "kernel-metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["id"] = kernel_id
    metadata["title"] = "CHEEZIE Ultra Machine V2"
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    subprocess.run([sys.executable, "-m", "kaggle", "kernels", "push", "-p", str(KERNEL), "--accelerator", "NvidiaL4"], check=True)
    print(kernel_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
