from __future__ import annotations

import json
from pathlib import Path
import shutil
import yaml


ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "state" / "acceptance.json"
REQUIRED = {
    "local_render": True,
    "kaggle_wan22_l4": True,
    "tiktok_account_getcheezie": True,
    "tiktok_private_post": True,
    "instagram_account_cheezie": True,
    "instagram_test_publish": True,
}


def main() -> int:
    if not PROOF.exists():
        raise RuntimeError("No acceptance proof. Production remains disabled.")
    proof = json.loads(PROOF.read_text(encoding="utf-8"))
    failed = [key for key, expected in REQUIRED.items() if proof.get(key) is not expected]
    if failed:
        raise RuntimeError("Acceptance incomplete: " + ", ".join(failed))
    src = ROOT / "config" / "production.example.yml"
    cfg = yaml.safe_load(src.read_text(encoding="utf-8"))
    cfg["automation"]["enabled"] = True
    cfg["publishing"]["dry_run"] = False
    target = ROOT / "config" / "production.yml"
    target.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
