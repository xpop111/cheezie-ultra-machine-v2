from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    raw: dict[str, Any]
    root: Path = ROOT

    @property
    def product_image(self) -> Path:
        return self.root / self.raw["product_image"]

    @property
    def publishing_dry_run(self) -> bool:
        return bool(self.raw["publishing"]["dry_run"])

    @property
    def automation_enabled(self) -> bool:
        return bool(self.raw["automation"]["enabled"])


def load_settings(path: str | Path | None = None) -> Settings:
    chosen = Path(path or os.getenv("CHEEZIE_CONFIG", ROOT / "config" / "production.yml"))
    if not chosen.exists():
        chosen = ROOT / "config" / "production.example.yml"
    with chosen.open("r", encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    return Settings(raw=raw)


def require_env(*names: str) -> dict[str, str]:
    values = {name: os.getenv(name, "").strip() for name in names}
    missing = [name for name, value in values.items() if not value]
    if missing:
        raise RuntimeError("Missing required secrets: " + ", ".join(missing))
    return values
