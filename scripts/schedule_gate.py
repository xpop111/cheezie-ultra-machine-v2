from __future__ import annotations

from datetime import datetime
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

from cheezie_ultra.config import load_settings


def main() -> int:
    settings = load_settings()
    now = datetime.now(ZoneInfo(settings.raw["timezone"]))
    requested = os.environ.get("CHEEZIE_SLOT")
    times = settings.raw["automation"]["publish_times"]
    if requested is not None:
        slot = int(requested)
    else:
        hhmm = now.strftime("%H:%M")
        if hhmm not in times:
            print(json.dumps({"run": False, "local_time": hhmm}))
            return 3
        slot = times.index(hhmm)
    print(json.dumps({"run": True, "date": now.date().isoformat(), "slot": slot, "local_time": now.strftime("%H:%M")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
