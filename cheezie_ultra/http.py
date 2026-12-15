from __future__ import annotations

import json
import mimetypes
from pathlib import Path
import uuid
from urllib import request, parse, error


class ApiError(RuntimeError):
    pass


def json_request(url: str, *, method: str = "GET", headers: dict[str, str] | None = None, payload=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    merged = {"Accept": "application/json", **(headers or {})}
    if body is not None:
        merged.setdefault("Content-Type", "application/json; charset=UTF-8")
    req = request.Request(url, data=body, headers=merged, method=method)
    try:
        with request.urlopen(req, timeout=90) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:2000]
        raise ApiError(f"HTTP {exc.code} from {url}: {detail}") from exc


def multipart_upload(url: str, file_path: Path, fields: dict[str, str], headers: dict[str, str] | None = None):
    boundary = "----cheezie" + uuid.uuid4().hex
    chunks: list[bytes] = []
    for key, value in fields.items():
        chunks += [f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode()]
    mime = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    chunks += [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"{file_path.name}\"\r\nContent-Type: {mime}\r\n\r\n".encode(),
        file_path.read_bytes(),
        f"\r\n--{boundary}--\r\n".encode(),
    ]
    req = request.Request(url, data=b"".join(chunks), method="POST", headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}", **(headers or {})
    })
    try:
        with request.urlopen(req, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        raise ApiError(f"Upload failed HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:2000]}") from exc
