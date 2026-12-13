#!/usr/bin/env python3
"""Explicit, hash-checked download of ONE approved artifact. Nothing else.

Safety contract:
- No download without BOTH --allow-download and --i-approve-this-download.
- HTTPS only, host allowlist (official sources from audit/official-availability.md).
  No gated/paid/account data, no tokens read from env, no Kaggle/HF-gated.
- Caller must supply expected --sha256 (from the official repo/README) and
  --max-bytes; download aborts past the cap, hash mismatch deletes the file.
- Destination must be explicit and not already exist. Redirects to a
  non-allowlisted host abort.
Examples (verify URL+hash against the pinned repo first; do not trust these):
  Stable Signature extractor: dl.fbaipublicfiles.com/ssl_watermarking/dec_48b.pth
  B-Free weights zip: www.grip.unina.it/download/prog/B-Free/weights/BFREE_dino2reg4.zip
Do NOT fetch: B-Free 360k training set, SD checkpoints, ImageDetectBench data
without a separate explicit approval recorded in the run record.
"""
import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, require_approval

ALLOWED_HOSTS = {"github.com", "objects.githubusercontent.com", "raw.githubusercontent.com",
                 "dl.fbaipublicfiles.com", "www.grip.unina.it", "grip-unina.github.io"}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", required=True)
    p.add_argument("--dest", required=True)
    p.add_argument("--sha256", required=True, help="expected SHA-256 from the official source")
    p.add_argument("--max-bytes", type=int, required=True, help="hard size cap; abort beyond it")
    p.add_argument("--allow-download", action="store_true")
    p.add_argument("--i-approve-this-download", action="store_true",
                   help="explicit user approval for this exact artifact/licence")
    args = p.parse_args()

    require_approval(args.allow_download, "--allow-download", "downloading")
    require_approval(args.i_approve_this_download, "--i-approve-this-download",
                     "downloading this artifact (licence checked by user)")
    url = urlparse(args.url)
    if url.scheme != "https" or url.hostname not in ALLOWED_HOSTS:
        die(f"URL not https on an allowlisted official host {sorted(ALLOWED_HOSTS)}: {args.url}")
    if len(args.sha256) != 64 or any(c not in "0123456789abcdef" for c in args.sha256.lower()):
        die("--sha256 must be 64 hex chars, copied from the official repo/README")
    dest = Path(args.dest).expanduser()
    if dest.exists():
        die(f"destination already exists, refusing to overwrite: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    h, total = hashlib.sha256(), 0
    print(f"downloading {args.url} -> {dest} (cap {args.max_bytes} bytes)")
    try:
        with urllib.request.urlopen(args.url, timeout=60) as resp, part.open("wb") as fh:
            final_host = urlparse(resp.geturl()).hostname
            if final_host not in ALLOWED_HOSTS:
                die(f"redirected to non-allowlisted host {final_host}; aborting")
            while True:
                block = resp.read(1 << 20)
                if not block:
                    break
                total += len(block)
                if total > args.max_bytes:
                    die(f"exceeded --max-bytes {args.max_bytes}; aborting and deleting partial file")
                h.update(block)
                fh.write(block)
    except SystemExit:
        part.unlink(missing_ok=True)
        raise
    except OSError as exc:
        part.unlink(missing_ok=True)
        die(f"download failed: {exc}")
    if h.hexdigest() != args.sha256.lower():
        part.unlink(missing_ok=True)
        die(f"SHA-256 mismatch: expected {args.sha256.lower()}, got {h.hexdigest()}; file deleted")
    part.rename(dest)
    print(f"OK {dest} ({total} bytes, sha256 verified)")


if __name__ == "__main__":
    main()
