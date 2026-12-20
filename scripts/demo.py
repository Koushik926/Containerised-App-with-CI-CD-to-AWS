"""Exercise the local TaskFlow API with a disposable demo account."""

import json
import secrets
import sys
from http.client import HTTPConnection, HTTPException
from uuid import uuid4


def request(method, path, expected, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    conn = HTTPConnection("127.0.0.1", 8000, timeout=10)
    try:
        body = json.dumps(data) if data is not None else None
        conn.request(method, "/api/v1" + path, body, headers)
        response = conn.getresponse()
        if response.status != expected:
            raise RuntimeError(f"{method} {path} returned {response.status}, expected {expected}")
        print(f"{response.status}  {method:6}  {path}")
        return json.loads(response.read()) if expected != 204 else None
    finally:
        conn.close()


def run():
    email = f"lab-{uuid4().hex}@example.com"
    credentials = {"email": email, "password": secrets.token_urlsafe(24)}
    request("POST", "/auth/register", 201, credentials)
    token = request("POST", "/auth/login/json", 200, credentials)["access_token"]
    task = request("POST", "/tasks", 201, {"title": "Test TaskFlow", "priority": "high"}, token)
    path = f"/tasks/{task['id']}"
    try:
        found = request("GET", "/tasks?priority=high&status=todo", 200, token=token)
        if [item["id"] for item in found] != [task["id"]]:
            raise RuntimeError("The new task was missing from the filtered list")
        updated = request("PATCH", path, 200, {"status": "done"}, token)
        if updated["status"] != "done":
            raise RuntimeError("The task did not reach the done state")
    finally:
        request("DELETE", path, 204, token=token)
    request("GET", path, 404, token=token)
    print("PASS  Task created, filtered, completed and deleted. The local demo account remains.")


if __name__ == "__main__":
    try:
        run()
    except (OSError, HTTPException, RuntimeError, KeyError, ValueError, TypeError) as error:
        print(f"FAIL  {error}", file=sys.stderr)
        sys.exit(1)
