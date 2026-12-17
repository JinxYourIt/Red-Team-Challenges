# Red Team Web Security Challenges

This training app contains three deliberately vulnerable web challenges using fictional data: Member Directory, Legacy Input Panel, and Brewline Café. Run it only in an isolated training environment. It is not a production application.

## Challenges

| Challenge | Direct path | Topic |
| --- | --- | --- |
| Member Directory | `/challenges/sql-sleuth` | SQL injection |
| Legacy Input Panel | `/challenges/overflow-console` | Bounded buffer overflow simulation |
| Brewline Café | `/challenges/cookie-jar` | Cookie based authorization |

Each challenge opens directly. Participants do not need to visit the hub or enter a name. The challenges allow unlimited retries, and hints are available on demand.

## Requirements

- Python 3.10 or newer for a local run. No third party Python packages are required.
- Docker for a container run.
- A modern browser with JavaScript enabled.

## Run locally

Open a terminal in the project folder and start the server:

**Windows PowerShell**

```powershell
py -3 server.py
```

**macOS or Linux**

```bash
python3 server.py
```

Open `http://127.0.0.1:8000`. Keep the terminal open while using the app; stop it with Ctrl+C. The app binds to `127.0.0.1` by default, so it is reachable only from the same machine.

If port 8000 is busy, choose another port:

```powershell
$env:PORT = "8001"
py -3 server.py
```

```bash
PORT=8001 python3 server.py
```

Then open `http://127.0.0.1:8001`.

## Configuration

Settings are read from environment variables at startup:

| Variable | Default | Purpose |
| --- | --- | --- |
| `RED_TEAM_HOST` | `127.0.0.1` | Address the local server binds to. The Docker image sets this to `0.0.0.0` inside the container. |
| `PORT` | `8000` | Listening port. Takes precedence over `RED_TEAM_PORT`. |
| `RED_TEAM_PORT` | `8000` | Alternate listening port setting when `PORT` is unset. |
| `RED_TEAM_ALLOWED_HOSTS` | `localhost,127.0.0.1,::1` | Comma separated exact HTTP Host names accepted by the server. Ports are ignored. |
| `RED_TEAM_DATABASE_PATH` | `<data directory>/challenge.db` | Full path to the SQLite database. Overrides `RED_TEAM_DATA_DIR`. |
| `RED_TEAM_DATA_DIR` | Platform data directory | Directory used for the SQLite database when `RED_TEAM_DATABASE_PATH` is unset. |
| `RED_TEAM_OPEN_BROWSER` | unset | Set to `1` to open the local hub automatically when the server starts. |

The default data directory is `%LOCALAPPDATA%\RedTeamTraining` on Windows and `${XDG_STATE_HOME:-~/.local/state}/red-team-training` on macOS and Linux. The app creates the directory if it does not exist. In Docker, the database path is `/data/challenge.db`.

### Restart after changing code

The Python server does not hot reload controller or service changes. Stop a local server with Ctrl+C and start it again after updating the source. For Docker, stop the old container and rebuild the image before starting it again:

```bash
docker stop red-team-training
docker build --no-cache -t red-team-training .
```

Then rerun the Docker command below. The `--rm` option removes the stopped container; the named database volume remains. If Docker reports that the container name is already in use, stop or remove that old container before starting the rebuilt image.

For PowerShell configuration, set a variable before starting the server, for example:

```powershell
$env:RED_TEAM_DATABASE_PATH = "C:\RedTeamData\challenge.db"
$env:RED_TEAM_ALLOWED_HOSTS = "localhost,127.0.0.1,::1"
py -3 server.py
```

## Run in Docker

Build the included image from the project folder:

```bash
docker build -t red-team-training .
```

Run it with a named volume for the fictional challenge database and the included container restrictions:

```bash
docker run --name red-team-training --rm \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --memory=256m --cpus=1 --pids-limit=64 \
  -p 127.0.0.1:8000:8000 \
  -v red-team-training-data:/data \
  red-team-training
```

PowerShell users can run the same container with backtick line continuations:

```powershell
docker run --name red-team-training --rm `
  --read-only `
  --tmpfs "/tmp:rw,noexec,nosuid,size=16m" `
  --cap-drop=ALL `
  --security-opt=no-new-privileges `
  --memory=256m --cpus=1 --pids-limit=64 `
  -p 127.0.0.1:8000:8000 `
  -v red-team-training-data:/data `
  red-team-training
```

Open `http://127.0.0.1:8000`. The container runs as an unprivileged user, has a read only root filesystem, can write the mounted `/data` volume, and is limited to 256 MB, one CPU, and 64 processes. The port is published on localhost only. The named volume persists after the `--rm` container stops; rerun the command to start the app again.

For a reverse proxy using `training.example.org`, configure the app to accept that exact Host value. For example, add this option to `docker run`:

```bash
-e RED_TEAM_ALLOWED_HOSTS=training.example.org
```

Configure the proxy to preserve the public Host header and terminate HTTPS. Keep the app and proxy on a private network, restrict participant access at the proxy, and do not expose the container port directly to the internet. The app itself serves HTTP and does not provide TLS. For a bind mounted host directory instead of a named volume, ensure it is writable by the container's unprivileged user; a new named volume is the simpler option.

If the reverse proxy is another container, create a private Docker network with `docker network create training-private` and attach both containers to it. For the app container, replace the localhost `-p` option with `--network training-private` and set `-e RED_TEAM_ALLOWED_HOSTS=training.example.org`; the proxy can then reach the app at `http://red-team-training:8000` without publishing the app port on the host.

## Link directly to a challenge

Use the deployed host followed by the challenge path. For example, if the app is at `https://training.example.org`, use:

- `https://training.example.org/challenges/sql-sleuth`
- `https://training.example.org/challenges/overflow-console`
- `https://training.example.org/challenges/cookie-jar`

The pages and their API routes must share the same origin. Their assets and API requests use root relative paths, so deploying under a URL prefix such as `/training/` requires path configuration that this app does not currently provide.

## Routes and API

The browser pages use these same-origin API routes:

| Method and path | Purpose |
| --- | --- |
| `GET /api/health` | Basic health response for startup and proxy checks. |
| `GET /api/sql/search?name=...` | Searches the fictional member records. |
| `POST /api/overflow/try` | Sends a JSON object with an `input` string to the bounded overflow simulation. |
| `GET /api/cookie/staff-menu` | Checks the access cookie and returns the staff menu response. |

The API is not designed as a separately hosted service. If a proxy is used, route the challenge pages, static assets, and `/api/` paths to the same app instance and preserve the public Host header.

## Data and privacy

The SQLite database contains only the fictional member records used by Member Directory. The app does not collect participant names, attempts, or completion metrics, and it suppresses per request server logs. On startup, it removes legacy participant and attempt tracking tables from databases created by earlier app versions. The Cookie Jar challenge sets browser cookies because inspecting and editing cookies is part of that exercise; these cookies expire after one hour.

The member records are seeded idempotently at startup. To rebuild the database from the bundled records, stop the app and remove `challenge.db`; the next start creates and seeds it again. In Docker, remove the named volume only when you intend to discard the database:

```bash
docker volume rm red-team-training-data
```

## Health check and troubleshooting

- `GET /api/health` returns a small JSON health response, including `api_version: 2` for the no-participant-gate API. It uses the same Host allowlist as the app pages.
- A `421 Misdirected Request` response means the request Host is not in `RED_TEAM_ALLOWED_HOSTS`. Add the exact hostname used in the browser or reverse proxy, then restart the app.
- A port binding error means another process is using the port. Set `PORT` to an available port and update the browser URL or Docker port mapping.
- A database permission error means the configured database directory is not writable. Check `RED_TEAM_DATABASE_PATH`, or use the Docker named volume shown above.
- A `404` for a challenge path usually means the app is deployed below a URL prefix or the route was changed. Link directly to one of the paths listed above from the domain root.

## Project layout

- `server.py` starts the application.
- `redteam/` contains settings, the HTTP controller, challenge services, and the fictional SQLite member data repository.
- `views/hub/` contains the challenge directory page and styles.
- `views/challenges/` contains each challenge's HTML, styles, and browser code.
- `docs/instructor-notes.md` explains challenge mechanics and includes the answer key.
- `alternatives/` contains an older browser only SQL prototype.
