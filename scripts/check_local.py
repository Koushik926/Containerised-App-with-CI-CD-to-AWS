"""Smoke-test TaskFlow on localhost using only the Python standard library."""

import http.client
import json
import re
import subprocess
import sys
import time
from pathlib import Path


def check(path):
    """Return an HTTP success flag and a short safe status, without logging bodies."""
    connection = http.client.HTTPConnection("127.0.0.1", 8000, timeout=3)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            return False, f"HTTP {response.status}"
        if path != "/version":
            return True, "HTTP 200"
        payload = json.loads(response.read(8192))
        sha = payload.get("git_sha") if isinstance(payload, dict) else None
        if not isinstance(sha, str) or not re.fullmatch(r"[a-fA-F0-9]{7,40}", sha):
            return False, "no usable git_sha; start the app with make dev"
        return True, sha.lower()
    except (OSError, http.client.HTTPException):
        return False, "cannot reach the local API"
    except (ValueError, UnicodeError):
        return False, "expected a JSON version response"
    finally:
        connection.close()


def main():
    try:
        expected = (
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=Path(__file__).resolve().parents[1],
                stderr=subprocess.DEVNULL,
                text=True,
            )
            .strip()
            .lower()
        )
    except (OSError, subprocess.CalledProcessError):
        print("Run this check from a TaskFlow Git clone with Git installed.")
        return 2

    deadline = time.monotonic() + 60
    for path in ("/health/live", "/health/ready"):
        while True:
            ok, status = check(path)
            if ok:
                print(f"PASS  {path}  {status}")
                break
            if time.monotonic() >= deadline:
                print(f"FAIL  {path}  {status}")
                print("Inspect docker compose ps and make logs locally.")
                return 1
            time.sleep(2)

    ok, value = check("/version")
    if not ok:
        print(f"FAIL  /version  {value}")
        return 1
    if not expected.startswith(value):
        print("FAIL  /version  running build differs from HEAD. Rebuild with make dev.")
        return 1
    print(f"PASS  /version  git_sha matches HEAD ({value[:7]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
