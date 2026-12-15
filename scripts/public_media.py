from __future__ import annotations

import argparse
import json
import mimetypes
import os
from pathlib import Path
from urllib import request, parse, error


API = "https://api.github.com"


def call(url: str, *, token: str, method: str = "GET", payload=None, data: bytes | None = None, content_type="application/json", allow_404: bool = False):
    body = data if data is not None else (json.dumps(payload).encode() if payload is not None else None)
    req = request.Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "Content-Type": content_type,
    })
    try:
        with request.urlopen(req, timeout=300) as response:
            raw = response.read()
            return json.loads(raw) if raw else {}
    except error.HTTPError as exc:
        if allow_404 and exc.code == 404:
            return {}
        detail = exc.read().decode("utf-8", "replace")[:2000]
        raise RuntimeError(f"GitHub HTTP {exc.code}: {detail}") from exc


def host(video: Path, day: str) -> str:
    token = os.environ["GH_TOKEN"]
    repo = os.environ["GITHUB_REPOSITORY"]
    repository = call(f"{API}/repos/{repo}", token=token)
    if repository.get("private") is not False:
        raise RuntimeError("Instagram URL publishing requires this media repository to be public")
    tag = f"cheezie-media-{day}"
    releases = call(f"{API}/repos/{repo}/releases/tags/{tag}", token=token, allow_404=True)
    if not releases.get("id"):
        releases = call(f"{API}/repos/{repo}/releases", token=token, method="POST", payload={
            "tag_name": tag, "name": f"CHEEZIE media {day}", "draft": False, "prerelease": False,
            "body": "Temporary machine-generated publishing assets; removed by retention policy.",
        })
    upload = releases["upload_url"].split("{")[0] + "?" + parse.urlencode({"name": video.name})
    asset = call(upload, token=token, method="POST", data=video.read_bytes(), content_type=mimetypes.guess_type(video.name)[0] or "video/mp4")
    url = asset.get("browser_download_url")
    if not url:
        raise RuntimeError(f"No public media URL returned: {asset}")
    print(url)
    return url


def main() -> int:
    p = argparse.ArgumentParser(); p.add_argument("video", type=Path); p.add_argument("--date", required=True)
    args = p.parse_args(); host(args.video, args.date); return 0


if __name__ == "__main__":
    raise SystemExit(main())
