# TaskFlow API • Check your first local build

Is your API process running? Can it reach PostgreSQL? Is it serving the revision you just built? This exercise checks each question separately. No AWS account or cloud credentials are needed.

## Start the development stack

Use a fresh Git clone on macOS or Linux, or WSL with Docker integration. You need Git, Make, Docker with Compose v2, and Python 3.9+ on your computer. Start Docker first. Port 8000 needs to be free.

The development API listens on 127.0.0.1 port 8000. Keep local settings in the ignored `.env` file. Never use production credentials for this exercise.

```bash
git clone https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS.git
cd Containerised-App-with-CI-CD-to-AWS
cp -n .env.example .env
make dev
make check-local
```

The first Docker build may take several minutes. The check allows about one minute for the services to become ready. The three expected results are below.

| Endpoint | Expected result | If it fails |
| --- | --- | --- |
| /health/live | HTTP 200 | Check whether the app started and port 8000 is available. |
| /health/ready | HTTP 200 | Check the database container and migration logs. |
| /version | The running Git revision matches your checkout | Rebuild with `make dev` after switching commits. |

If the check fails, run `docker compose ps` and inspect `make logs` locally. Press Ctrl+C to exit the log viewer. Avoid posting raw logs or credentials.

## Run the task demo

Run `python3 scripts/demo.py` against the local service. It registers a disposable user, logs in, creates a high-priority task, finds it with a filter, completes it and deletes it. The final GET should return 404 because the task has gone. Each run leaves one local demo account in your development database.

## Try one change

Open [the interactive API docs](http://localhost:8000/docs). Find the endpoint for listing tasks and inspect the available filters. Pick one filter you would use in a class project and note which parameter or example helped you understand it.

When finished, run `make down` in the same directory. This stops the development stack and preserves the database volume.

## Report a reproducible problem

If you hit a bug or unclear instruction, search [existing issues](https://github.com/Koushik926/Containerised-App-with-CI-CD-to-AWS/issues) first. Include the command, expected behavior, actual result, operating system, Compose version and output of `git rev-parse --short HEAD`. Remove private data, tokens, keys, connection strings and local usernames. If everything worked, there is no need to open a ticket.
