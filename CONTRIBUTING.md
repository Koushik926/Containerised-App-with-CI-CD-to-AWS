# Contributing to TaskFlow

A useful first contribution is a reproducible problem from [the local walkthrough](docs/first-run.md). You can also improve an example or add a test for an API behavior that a client depends on.

## Report a problem

Search [existing issues](https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS/issues) before opening a new one. Include your operating system, Git revision, the smallest steps that reproduce the problem, and the result you expected. Remove personal data, cookies, database URLs, credentials and tokens. For sensitive reports, follow [SECURITY.md](SECURITY.md).

## Change the code

1. Fork the repository, clone your fork and create a branch based on the latest main.
2. Use Python 3.12 and Docker Compose v2. Run `make install` to create the local environment and install development tools.
3. Add a test that demonstrates the bug or new behavior. Keep the change focused. Database schema changes should include an Alembic revision and a migration test.
4. Run `make lint` and `make test`. If the behavior is visible through HTTP, also run `make dev`, `make check-local` and `python3 scripts/demo.py`. Stop the development stack with `make down`.
5. Open a pull request against main. Explain what changed, link any real issue, and include the commands you ran and their results. Mention any checks that need a different environment.

## Where things live

| Area | Files |
| --- | --- |
| Request handlers and validation | `app/api/v1/`, `app/schemas/` |
| Query behavior and models | `app/services/`, `app/models/` |
| Database changes | `alembic/versions/` |
| Test setup | `tests/conftest.py` |
| Automation | `.github/workflows/`, `scripts/` |

A maintainer reviews behavior, test results and migration impact before merging. A merge into main can publish an image and start a configured deployment. See [deployment notes](docs/deployment.md).
