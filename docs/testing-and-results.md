# How to verify a change

## Reproduce the checks

Use Python 3.12, Git, Make and Docker Compose v2 with support for `up --wait`. From a clean checkout, run `make install`, `make lint` and `make test`. The Makefile uses a temporary PostgreSQL 16 database on port 5433. It waits for readiness, applies Alembic migrations, runs pytest with branch coverage and stops the test database on exit.

The test fixture requires a database name ending in `_test`. It wraps each test in a transaction with savepoints so a service can commit without leaking records into the next test. Always use a disposable database. For CI, see [the workflow](../.github/workflows/ci-cd.yml).

## Local verification on 20 December 2026

| Check | Result |
| --- | --- |
| Python 3.12.16, PostgreSQL 16.2, Alembic revision 001 | Migration applied on an empty database |
| pytest with branch coverage | 70 passed, 87.87% total coverage against an 85% threshold |
| Isolation after the test suite | Zero users and zero tasks in the fresh test database |
| Local Uvicorn smoke test | Liveness, readiness and build revision matched |
| HTTP task demo | Registration, login, create, filter, update, delete and confirmation passed |

These results used a local PostgreSQL process and Python environment. Check [GitHub Actions](https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS/actions) for hosted workflow results. Container publishing, Terraform, EC2 and rollback require separate verification.

## Regression checks

- **Migration compatibility.** On an empty migrated database, insert a high-priority task with the default status. The API should return `todo` and `high`. Rebuilding tables from the Python models can hide a mismatch with the database schema.
- **Partial updates.** Omitting a field preserves the existing value. A null description clears the text. A null title, status or priority returns 422.
- **Pagination.** When several tasks share a due date, the task ID breaks ties. Request one row per page and check that every ID appears once.
- **Ownership.** Fetching or modifying a task from another account should return 404.

The relevant tests are in [test_tasks.py](../tests/test_tasks.py), [test_auth.py](../tests/test_auth.py), [test_services.py](../tests/test_services.py) and [test_ops.py](../tests/test_ops.py).
