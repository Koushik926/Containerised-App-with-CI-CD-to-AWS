# TaskFlow API

[![CI](https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS/actions/workflows/ci-cd.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-286954)](LICENSE)

**A FastAPI and PostgreSQL project for learning how to test and ship a REST API.** Run a task from registration to deletion, inspect the database migration, and check that the live process serves the commit you built. The local walkthrough needs no AWS account.

[First-run guide](docs/first-run.md) · [Test results](docs/testing-and-results.md) · [Contributing](CONTRIBUTING.md) · [Report a bug](https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS/issues/new/choose)

## Run it locally

Start Docker with Compose v2. Use a terminal with Git, Make and Python 3.9 or newer. Docker supplies Python 3.12 for the API. The local development stack binds to 127.0.0.1 on port 8000.

```bash
git clone https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS.git
cd Containerised-App-with-CI-CD-to-AWS
cp -n .env.example .env
make dev
make check-local
python3 scripts/demo.py
```

Open [the API explorer](http://127.0.0.1:8000/docs) or [the running build](http://127.0.0.1:8000/). Use `make logs` to investigate startup and `make down` to stop the stack. The development database persists in a named volume.

### What the demo checks

The demo uses a disposable local account. Each run retains one account, deletes the task and prints HTTP status codes. It never prints credentials or tokens.

| Request under `/api/v1` | Expected result |
| --- | --- |
| `POST /auth/register` and `POST /auth/login/json` | 201 and 200. Receive a bearer token. |
| `POST /tasks` | 201. Create a high-priority task. |
| `GET /tasks?priority=high&status=todo` | 200. Find the new task. |
| `PATCH /tasks/{id}` | 200. Set its status to `done`. |
| `DELETE /tasks/{id}` then `GET /tasks/{id}` | 204 followed by 404. Confirm deletion. |

For manual requests, use **Authorize** in the API explorer with a registered email in the username field. The form login route is `POST /api/v1/auth/login`. Task lists also support `skip`, `limit`, `sort_by` and `sort_order`. Each user can access only their own tasks.

## Identify a failing layer

| Check | What it proves |
| --- | --- |
| `GET /health/live` | The API can answer a request. |
| `GET /health/ready` | A PostgreSQL query succeeded. A 503 means the database check failed. |
| `GET /version` | The running build reports a Git revision. `make check-local` compares it with the checkout. |
| `GET /metrics` | The app exposes metrics in Prometheus format. |

A readiness check can pass even when a write fails. For example, PostgreSQL migration 001 stores `todo`, while the Python enum member is named `TODO`. The app stores the lowercase value. The tests run against the migration to catch this kind of mismatch.

## Develop and test

For local development outside Docker, install Python 3.12. The test database runs in a separate container on 127.0.0.1 port 5433.

```bash
make install
make lint
make test
```

The suite covers authentication, task ownership, filtering, updates, pagination and service health. Each test runs inside a transaction that rolls back. The [testing guide](docs/testing-and-results.md) explains the 85% coverage threshold and how to reproduce the checks.

## Build and deploy

Pull requests and branch pushes run checks and build images for AMD64 and ARM64. A push to `main` can also publish to GitHub Container Registry, scan the image and deploy to a configured EC2 instance. The [deployment guide](docs/deployment.md) describes the required settings, rollback procedure and limitations. The cloud example can incur charges.

## Participate

Maintained by [Koushik926](https://github.com/Koushik926). Feedback from fresh installs, examples for API clients and regression tests are welcome. Start with [the contributor guide](CONTRIBUTING.md). Use the [security reporting instructions](SECURITY.md) for sensitive concerns.

Released under the [MIT License](LICENSE).
