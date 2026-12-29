# Machine-Based CTF Challenges

This branch adds isolated Docker machines to the existing CTF competition platform.

## Requirements

- Docker Desktop running on the backend host.
- Python dependencies installed from `backend/requirements.txt`.
- PostgreSQL database configured through the existing project `.env`.
- The backend must run on the same host as the Docker daemon. Do not expose the Docker socket to the browser or participants.

## One-time database migration

The existing database may already have a `challenges` table. SQLAlchemy's `create_all()` does not add columns to existing tables, so run this migration once from the repository root:

```powershell
psql -U postgres -d ctf_toolkit -f backend/migrations/001_machine_instances.sql
```

Use the PostgreSQL username and database name configured for your environment if they differ.

## Build the Linux challenge image

Run from the repository root:

```powershell
docker build -t ctf-linux-basics:v1 -f backend/docker/challenges/linux-basics/Dockerfile backend/docker/challenges/linux-basics
```

The image deliberately contains no flag. The backend creates a random flag for each participant and injects it into that participant's container at launch time. The development defaults allow 8 active containers globally and 1 per participant; configure `CTF_MAX_ACTIVE_INSTANCES` and `CTF_MAX_ACTIVE_PER_USER` in the backend environment after sizing the host.

## Install backend and frontend dependencies

Backend:

```powershell
cd backend
pip install -r requirements.txt
```

Frontend (in a second terminal):

```powershell
cd frontend
npm install
```

## Start the application

Backend:

```powershell
cd backend
python -m uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm run dev
```

## Create a machine challenge

1. Sign in with an administrator account and open **Admin**.
2. Create a challenge as usual.
3. Enable **Launch an isolated Linux machine for each participant**.
4. Keep the prepared image `ctf-linux-basics:v1` selected.
5. Set the instance lifetime (5–240 minutes).
6. Save the challenge and make sure its competition is active.

Static challenges require an admin-supplied flag. Machine challenges do not need a seed flag; each instance receives its own generated flag at launch.

## Participant flow

1. The participant joins the competition.
2. They open the machine challenge and select **Launch Linux Machine**.
3. FastAPI creates a dedicated, restricted Docker container and records its owner.
4. The participant is taken to a dedicated, full-screen machine workspace. It contains the interactive Ubuntu terminal, mission brief, flag submission, and a shortcut back to the existing CTF utility tools.
5. The browser terminal connects to FastAPI over WebSocket. FastAPI relays terminal input/output to the participant's container; the browser never receives Docker access.
6. The participant investigates the Linux filesystem and submits the recovered flag from the workspace.
7. The backend checks ownership, challenge, competition, expiry, and the instance-specific flag hash before awarding the existing challenge points.
8. The participant can return to the machine from the toolkit header, reconnect the terminal, or stop the machine manually. A backend cleanup worker also removes expired containers every 30 seconds.

## Container restrictions

Each machine uses:

- An unprivileged `ctf` user.
- No network interface (`network_mode=none`).
- 256 MB memory, 0.5 CPU core, and 128 process limit.
- All Linux capabilities dropped.
- `no-new-privileges`.
- A read-only root filesystem with small temporary filesystems.
- No host filesystem mounts and no Docker socket inside the container.

## Important deployment note

This is a local-host prototype and should be tested with a small number of participants first. A laptop with 8 GB RAM is not an appropriate host for 50 concurrent Linux containers. Use a dedicated Linux server with monitored resource limits for a real 50-person event. Do not expose the Docker daemon or vulnerable challenge containers directly to the public internet.


## Participant interface

- The competition arena displays challenge cards in a responsive grid.
- Participants can search by challenge name/description and filter by category or difficulty.
- Machine challenges open a dedicated workspace at `/machine/{instance_id}` after launch.
- The workspace keeps the terminal, challenge brief, flag submission and toolkit shortcut together.
- The machine instance is owned by the authenticated participant. The status endpoint exposes its challenge and competition IDs so the workspace can restore its context after a page refresh.
- The toolkit header provides a return link to the active machine workspace.

## Local verification checklist

1. Create a **new** competition whose start time is in the past and end time is in the future. An ended competition cannot launch machines.
2. Create an active machine challenge using `ctf-linux-basics:v1`, with a clear mission description, points, and optional hint.
3. Join as a participant and launch the machine. Confirm the browser navigates to the full-screen workspace.
4. In the terminal, run `whoami`, `pwd`, and `find / -type f -name 'flag.txt' 2>/dev/null`.
5. Read the discovered flag and submit it in the workspace. Confirm the success message and score award.
6. Use the toolkit shortcut and its header return link to verify that the same machine can be reopened.
7. Log in as a second participant and launch the same challenge. Confirm that a second container is created and that its flag differs.
8. Stop both machines and confirm their containers are removed from Docker.
