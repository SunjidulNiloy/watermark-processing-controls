"""Logging, hashing and capped idempotent downloads."""
from __future__ import annotations

import hashlib
import sys
import time
import urllib.request
from pathlib import Path


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def die(msg: str) -> None:
    print(f"FATAL: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(1)


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: str | Path, max_bytes: int,
             expected_size: int | None = None) -> Path:
    """Idempotent download with a hard size cap; prints size + SHA-256.

    A cached file is reused (and re-hashed) so reruns are resumable. Any
    size above the cap, or a mismatch with ``expected_size``, aborts.
    """
    dest = Path(dest)
    if dest.is_file() and dest.stat().st_size > 0:
        log(f"cached: {dest.name} ({dest.stat().st_size:,} bytes) "
            f"sha256={sha256_file(dest)}")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    log(f"downloading {url} -> {dest} (cap {max_bytes:,} bytes)")
    req = urllib.request.Request(url, headers={"User-Agent": "research-validation/1.0"})
    total = 0
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as out:
        clen = resp.headers.get("Content-Length")
        if clen and int(clen) > max_bytes:
            die(f"{url}: Content-Length {clen} exceeds cap {max_bytes}")
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                tmp.unlink(missing_ok=True)
                die(f"{url}: exceeded cap {max_bytes} bytes; aborted")
            out.write(chunk)
    if expected_size is not None and total != expected_size:
        tmp.unlink(missing_ok=True)
        die(f"{url}: size {total} != expected {expected_size}")
    tmp.replace(dest)
    log(f"done: {dest.name} {total:,} bytes sha256={sha256_file(dest)}")
    return dest
