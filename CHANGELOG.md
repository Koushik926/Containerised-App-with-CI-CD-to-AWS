# Changelog

## Unreleased

### Fixed

- Task creation now stores the lowercase status and priority values expected by PostgreSQL migration 001.
- Partial updates reject null titles, statuses and priorities with a validation response. Optional fields such as descriptions can still be cleared.
- Tasks with equal sort values use the ID as a tie-breaker across pages.
- The GitHub workflows no longer refer to secrets in an unsupported environment URL field. The build also produces the full commit tag used by the scanner and deploy job.

### Added

- A local readiness and revision check, an end-to-end task demo and a guide to reproducing the tests.
- Regression tests for partial updates and stable pagination. The suite now exercises the migrated database and rolls back each test's writes.

### Operator notes

- Development and test ports bind to loopback. Image publishing is restricted to pushes to main.
- Deployment and rollback require a verified `EC2_KNOWN_HOSTS` entry. Review [the operational notes](docs/deployment.md) before enabling either.
