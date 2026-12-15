from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    kernel_id = os.environ["KAGGLE_KERNEL_ID"]
    deadline = time.time() + 4 * 3600
    while time.time() < deadline:
        status = subprocess.check_output([sys.executable, "-m", "kaggle", "kernels", "status", kernel_id], text=True)
        print(status.strip(), flush=True)
        if "complete" in status.lower():
            break
        if any(word in status.lower() for word in ("error", "cancel")):
            return 2
        time.sleep(60)
    else:
        raise TimeoutError("Kaggle run did not finish in four hours")
    out = ROOT / "build" / "kaggle-output"
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "kaggle", "kernels", "output", kernel_id, "-p", str(out), "--force"], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
