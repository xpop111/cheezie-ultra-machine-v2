from __future__ import annotations

import math
from pathlib import Path
import wave

import numpy as np

from .config import require_env
from .http import json_request


def synthesize_asmr(path: Path, *, seconds: float = 5.1, seed: int = 0, rate: int = 48_000) -> Path:
    """Create original squeeze/tap Foley; no third-party music is embedded."""
    rng = np.random.default_rng(seed)
    n = int(seconds * rate)
    t = np.arange(n) / rate
    signal = np.zeros(n, dtype=np.float64)
    # Soft rubber friction/noise swells.
    for center, width, gain in [(0.8, .38, .32), (2.35, .55, .40), (4.15, .42, .34)]:
        env = np.exp(-0.5 * ((t - center) / width) ** 2)
        noise = rng.normal(0, 1, n)
        smoothed = np.convolve(noise, np.ones(72) / 72, mode="same")
        signal += gain * env * smoothed
    # Three tactile taps.
    for center in (0.32, 1.65, 3.35):
        dt = np.maximum(0, t - center)
        tap = (t >= center) * np.exp(-dt * 32) * np.sin(2 * math.pi * 145 * dt)
        signal += .20 * tap
    signal = np.tanh(signal * 2.4)
    signal /= max(1e-9, np.max(np.abs(signal)))
    pcm = (signal * 0.78 * 32767).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())
    return path


def tiktok_client_token() -> str:
    env = require_env("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET")
    from urllib import parse, request
    data = parse.urlencode({
        "client_key": env["TIKTOK_CLIENT_KEY"],
        "client_secret": env["TIKTOK_CLIENT_SECRET"],
        "grant_type": "client_credentials",
    }).encode()
    req = request.Request("https://open.tiktokapis.com/v2/oauth/token/", data=data, method="POST", headers={"Content-Type":"application/x-www-form-urlencoded"})
    with request.urlopen(req, timeout=30) as response:
        return __import__("json").loads(response.read())["access_token"]


def popular_commercial_tracks(country: str = "BE", limit: int = 20) -> list[dict]:
    token = tiktok_client_token()
    # Official TikTok Content Posting API Commercial Music Library endpoint.
    from urllib import parse
    url = "https://open.tiktokapis.com/v2/discovery/cml/trending_list/?" + parse.urlencode({
        "genre": "ALL", "country_code": country.upper(), "date_range": "7DAY"
    })
    data = json_request(url, headers={"Authorization": f"Bearer {token}"})
    tracks = data.get("data", {}).get("list", [])
    return sorted(tracks, key=lambda x: int(x.get("rank_position", 9999)))[: min(limit, 100)]
