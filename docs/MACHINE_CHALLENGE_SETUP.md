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
4. The browser terminal connects to FastAPI over WebSocket. FastAPI relays terminal input/output to the participant's container.
5. The participant discovers the flag inside the Linux environment and submits it with the instance ID.
6. The backend checks ownership, challenge, competition, expiry, and the instance-specific flag hash before awarding the existing challenge points.
7. The participant can stop the machine manually. A backend cleanup worker also removes expired containers every 30 seconds.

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
