from datetime import date
from pathlib import Path
import json

from cheezie_ultra.audio import synthesize_asmr
from cheezie_ultra.config import load_settings
from cheezie_ultra.creative import creative_for, seed_for
from cheezie_ultra.finish import probe


def test_five_unique_creatives():
    day = date(2026, 12, 15)
    creatives = [creative_for(day, i) for i in range(5)]
    assert len({c.scene for c in creatives}) == 5
    assert len({c.overlay for c in creatives}) == 5
    assert len({seed_for(day, i) for i in range(5)}) == 5


def test_product_asset_exists():
    settings = load_settings()
    assert settings.product_image.exists()


def test_original_asmr(tmp_path):
    wav = synthesize_asmr(tmp_path / "asmr.wav", seed=42)
    assert wav.stat().st_size > 100_000
    assert wav.read_bytes()[:4] == b"RIFF"
