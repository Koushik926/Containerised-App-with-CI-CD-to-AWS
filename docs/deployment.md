# Optional deployment to EC2

The local lab works without cloud infrastructure. The cloud configuration is a single-host example. Running it can create billable resources, publish packages and interrupt a running service. It requires independent review before use with real data.

## What runs when

| Event | Behavior |
| --- | --- |
| A branch push or a pull request to main | Check formatting and types, test with PostgreSQL and build a container for AMD64 and ARM64. |
| A push to main | Also publish the image to GHCR, run dependency and image scans, and attempt deployment when all four deployment settings are present. |
| Manual Rollback | Run a rollback against the configured host. An optional tag selects an image. |

The deployment job targets the GitHub environment named `production`. Its summary reports a skip if any required setting is missing. An audit warning alone does not stop deployment. Review the scan results before using an image. The Terraform workflow validates changes under `infra/terraform` without applying them.

## Prepare a host

1. Review the Terraform example in [infra/terraform](../infra/terraform/). If using it, copy `terraform.tfvars.example` to `terraform.tfvars`. Set the region, key pair and allowed SSH source for your environment. Inspect `terraform init`, `terraform validate` and `terraform plan` results before deciding whether to provision anything. Keep variable files and state private.
2. Verify that the runner can reach SSH over an approved network path. A home IP allowlist alone will not grant a hosted runner access. The workflow does not alter the firewall.
3. The host needs Docker Compose, access to the GHCR image and a deployment user with access to `/opt/taskflow`. Configure a private `/opt/taskflow/.env` file with a unique high-entropy `SECRET_KEY` and the appropriate `CORS_ORIGINS_STR`. Keep it readable only by the deployment account.
4. Review the [production Compose example](../docker-compose.prod.yml), including the example database credentials. Replace sample credentials consistently and configure TLS, backups and access controls before exposing a real service. The example probes use HTTP.
5. Configure the following secrets under the repository or its production environment. Review deployment protection rules before enabling them.

| Name | Purpose |
| --- | --- |
| `EC2_HOST` | Hostname or address reachable by the runner |
| `EC2_USER` | SSH account for this installation |
| `EC2_SSH_KEY` | Deployment key dedicated to the host |
| `EC2_KNOWN_HOSTS` | OpenSSH known-hosts entry verified against the server fingerprint through a trusted channel |

## Verify a deployment

Review the run summary and check `/health/ready` and `/version`. The returned `git_sha` should equal the full commit on main. The image has both a short and full `sha-` tag. The workflow uses the full one.

## Roll back

For a planned recovery, inspect [the rollback script](../scripts/rollback.sh) and the current database schema first. In Actions, select **Manual Rollback** from a trusted revision and specify a known-good tag, or leave it blank to use the host's `.previous_tag`. Confirm readiness and the reported revision. Restoring an image does not reverse schema migrations. A restart can cause downtime.
