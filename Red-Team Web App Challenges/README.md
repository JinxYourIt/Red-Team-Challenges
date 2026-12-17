# Red Team Web Security Challenges

Three introductory web security challenges using fictional data: SQL Sleuth, Overflow Console, and Cookie Jar Caper.

## Run locally

Install Python 3.10 or newer. No third-party Python packages are required.

Open a terminal in this project folder and run one of these commands:

**Windows PowerShell**

```powershell
py -3 server.py
```

**macOS or Linux**

```bash
python3 server.py
```

Then open `http://127.0.0.1:8000` in a browser. Keep the terminal open while using the challenges; press Ctrl+C there to stop the server. If port 8000 is busy, run `PORT=8001 python3 server.py` on macOS/Linux, or `$env:PORT=8001; py -3 server.py` in PowerShell, then open port 8001.

The server records attempts in `%LOCALAPPDATA%\RedTeamTraining\results.csv` on Windows, or `~/.local/state/red-team-training/results.csv` on macOS/Linux. The SQLite challenge database is created alongside that file.

## Project layout

- `redteam/` contains the HTTP controller, challenge services, persistence repositories, settings, and startup wiring.
- `views/` contains the hub and challenge HTML, CSS, and JavaScript.
- `docs/instructor-notes.md` summarizes the challenge mechanics and defensive takeaways.
- `alternatives/` keeps the original browser-only SQL prototype.
## Run in a container

Install Docker, then from the project folder build the image:

```bash
docker build -t red-team-training .
```

Start it with a named volume so the results CSV and SQLite database persist when the container stops:

```bash
docker run --name red-team-training --rm \
  -p 127.0.0.1:8000:8000 \
  -v red-team-training-data:/data \
  red-team-training
```

Open `http://127.0.0.1:8000`. The container listens on port 8000 and saves `results.csv` and `challenge.db` in `/data`. The `127.0.0.1` port binding makes it reachable only from the Docker host; to share it with participants, deploy on a host you control and put approved access controls and HTTPS in front of it before exposing it to a network. Stop it with Ctrl+C. Since `--rm` removes the stopped container, rerun the same command to start it again; the named data volume is retained.