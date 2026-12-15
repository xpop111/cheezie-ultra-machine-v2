from __future__ import annotations

from pathlib import Path
import os
import time
from urllib import request

from .config import require_env
from .http import json_request, ApiError


TIKTOK = "https://open.tiktokapis.com/v2"


def tiktok_creator_info() -> dict:
    token = require_env("TIKTOK_ACCESS_TOKEN")["TIKTOK_ACCESS_TOKEN"]
    return json_request(f"{TIKTOK}/post/publish/creator_info/query/", method="POST", headers={"Authorization": f"Bearer {token}"}, payload={})


def publish_tiktok(video: Path, caption: str, *, privacy: str, song_clip_id: str | None = None) -> dict:
    token = require_env("TIKTOK_ACCESS_TOKEN")["TIKTOK_ACCESS_TOKEN"]
    size = video.stat().st_size
    post_info: dict = {
        "title": caption[:2200], "privacy_level": privacy,
        "disable_duet": False, "disable_comment": False, "disable_stitch": False,
        "brand_content_toggle": False,
        "brand_organic_toggle": True,
        "is_aigc": True,
    }
    if song_clip_id:
        post_info["music_sound_info"] = {"music_sound_id": song_clip_id}
    init = json_request(f"{TIKTOK}/post/publish/video/init/", method="POST", headers={"Authorization": f"Bearer {token}"}, payload={
        "post_info": post_info,
        "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1},
    })
    data = init.get("data", {})
    upload_url, publish_id = data.get("upload_url"), data.get("publish_id")
    if not upload_url or not publish_id:
        raise ApiError(f"TikTok did not return upload_url/publish_id: {init}")
    req = request.Request(upload_url, data=video.read_bytes(), method="PUT", headers={
        "Content-Type": "video/mp4", "Content-Length": str(size), "Content-Range": f"bytes 0-{size-1}/{size}"
    })
    with request.urlopen(req, timeout=300) as response:
        if response.status not in (200, 201, 202, 204):
            raise ApiError(f"TikTok upload returned {response.status}")
    return {"publish_id": publish_id, "init": init}


def tiktok_status(publish_id: str) -> dict:
    token = require_env("TIKTOK_ACCESS_TOKEN")["TIKTOK_ACCESS_TOKEN"]
    return json_request(f"{TIKTOK}/post/publish/status/fetch/", method="POST", headers={"Authorization": f"Bearer {token}"}, payload={"publish_id": publish_id})


def publish_instagram(video: Path, caption: str) -> dict:
    env = require_env("INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_USER_ID", "INSTAGRAM_VIDEO_URL")
    # Meta fetches the exact prepared H.264/AAC asset from the configured free public media endpoint.
    video_url = env["INSTAGRAM_VIDEO_URL"]
    base = "https://graph.instagram.com/v26.0"
    container = json_request(f"{base}/{env['INSTAGRAM_USER_ID']}/media", method="POST", payload={
        "media_type": "REELS", "video_url": video_url, "caption": caption,
        "share_to_feed": True, "access_token": env["INSTAGRAM_ACCESS_TOKEN"],
    })
    creation_id = container.get("id")
    if not creation_id:
        raise ApiError(f"Instagram did not create a media container: {container}")
    # Reel containers are processed asynchronously. Publishing immediately is
    # racy and commonly fails with "media not ready" on real accounts.
    status = {}
    deadline = time.monotonic() + 10 * 60
    while time.monotonic() < deadline:
        status = json_request(
            f"{base}/{creation_id}?fields=status_code,status&access_token={env['INSTAGRAM_ACCESS_TOKEN']}"
        )
        code = str(status.get("status_code", "")).upper()
        if code == "FINISHED":
            break
        if code in {"ERROR", "EXPIRED"}:
            raise ApiError(f"Instagram Reel processing failed: {status}")
        time.sleep(10)
    else:
        raise ApiError(f"Instagram Reel processing timed out: {status}")
    published = json_request(f"{base}/{env['INSTAGRAM_USER_ID']}/media_publish", method="POST", payload={
        "creation_id": creation_id, "access_token": env["INSTAGRAM_ACCESS_TOKEN"],
    })
    return {"container": container, "processing": status, "published": published, "video_url": video_url}
