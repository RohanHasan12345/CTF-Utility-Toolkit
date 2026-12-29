# ==========================================================
# MACHINE CHALLENGE INSTANCE ROUTES
# ==========================================================
# Participants can start, inspect and stop only their own
# machine. Docker itself remains private to the backend.
# ==========================================================

import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import secrets
import string

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
import jwt
from jwt import InvalidTokenError

from app.core.auth import get_current_user
from app.core.flag import hash_flag
from app.database.connection import get_db, session_local
from app.database.models import (
    Challenge, ChallengeInstance, Competition,
    CompetitionParticipants, User
)
from app.services.docker_manager import DockerManager
from app.services.auth_service import JWT_SECRET, JWT_ALGORITHM

router = APIRouter(prefix="/instances", tags=["Machine Instances"])
logger = logging.getLogger(__name__)

# Conservative defaults for a development laptop. Increase these only
# after sizing the dedicated Docker host for the expected participant load.
MAX_ACTIVE_INSTANCES = int(os.getenv("CTF_MAX_ACTIVE_INSTANCES", "8"))
MAX_ACTIVE_PER_USER = int(os.getenv("CTF_MAX_ACTIVE_PER_USER", "1"))


def _new_flag() -> str:
    """Generate a cryptographically random flag for one container."""
    alphabet = string.ascii_letters + string.digits
    token = "".join(secrets.choice(alphabet) for _ in range(32))
    return f"CTF{{{token}}}"


def _manager() -> DockerManager:
    try:
        return DockerManager()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/launch/{challenge_id}")
def launch_instance(
    challenge_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    challenge = db.query(Challenge).filter(
        Challenge.id == challenge_id,
        Challenge.is_active.is_(True),
    ).first()
    if not challenge:
        raise HTTPException(status_code=404, detail="CHALLENGE NOT FOUND")
    if not challenge.machine_enabled or not challenge.machine_image:
        raise HTTPException(status_code=400, detail="THIS IS NOT A MACHINE CHALLENGE")

    competition = db.query(Competition).filter(
        Competition.id == challenge.competition_id
    ).first()
    if not competition:
        raise HTTPException(status_code=404, detail="COMPETITION NOT FOUND")

    now = datetime.now(timezone.utc)
    if competition.is_cancelled or now < competition.start_time or now >= competition.end_time:
        raise HTTPException(status_code=400, detail="COMPETITION IS NOT ACTIVE")

    participant = db.query(CompetitionParticipants).filter(
        CompetitionParticipants.user_id == current_user.id,
        CompetitionParticipants.competition_id == competition.id,
    ).first()
    if not participant:
        raise HTTPException(status_code=403, detail="JOIN THE COMPETITION FIRST")

    existing = db.query(ChallengeInstance).filter(
        ChallengeInstance.user_id == current_user.id,
        ChallengeInstance.challenge_id == challenge.id,
        ChallengeInstance.status == "running",
        ChallengeInstance.expires_at > now,
    ).first()
    if existing:
        try:
            container = _manager().get_container(existing.docker_container_id)
            if container.status == "running":
                return {
                    "instance_id": existing.id,
                    "status": existing.status,
                    "expires_at": existing.expires_at,
                    "reused": True,
                }
        except Exception:
            existing.status = "stopped"
            existing.stopped_at = now
            db.commit()

    # Protect a small development host from one participant launching
    # many containers or all participants launching machines at once.
    active_for_user = db.query(func.count(ChallengeInstance.id)).filter(
        ChallengeInstance.user_id == current_user.id,
        ChallengeInstance.status == "running",
        ChallengeInstance.expires_at > now,
    ).scalar() or 0
    if active_for_user >= MAX_ACTIVE_PER_USER:
        raise HTTPException(status_code=429, detail="STOP YOUR CURRENT MACHINE BEFORE LAUNCHING ANOTHER")

    active_total = db.query(func.count(ChallengeInstance.id)).filter(
        ChallengeInstance.status == "running",
        ChallengeInstance.expires_at > now,
    ).scalar() or 0
    if active_total >= MAX_ACTIVE_INSTANCES:
        raise HTTPException(status_code=429, detail="MACHINE CAPACITY IS FULL. TRY AGAIN LATER.")

    instance_id = str(uuid4())
    flag = _new_flag()
    ttl = max(5, min(challenge.instance_ttl_minutes, 240))
    expires_at = min(now + timedelta(minutes=ttl), competition.end_time)

    manager = _manager()
    try:
        container = manager.create_instance(
            image=challenge.machine_image,
            flag=flag,
            labels={
                "ctf.instance_id": instance_id,
                "ctf.user_id": str(current_user.id),
                "ctf.challenge_id": str(challenge.id),
            },
        )
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Could not start the challenge machine: {str(exc)[:240]}",
        ) from exc

    record = ChallengeInstance(
        id=instance_id,
        user_id=current_user.id,
        challenge_id=challenge.id,
        competition_id=competition.id,
        docker_container_id=container.id,
        status="running",
        flag_hash=hash_flag(flag),
        created_at=now,
        expires_at=expires_at,
    )
    try:
        db.add(record)
        db.commit()
    except Exception:
        db.rollback()
        manager.stop_instance(container.id)
        raise

    return {
        "instance_id": instance_id,
        "status": "running",
        "expires_at": expires_at,
        "reused": False,
    }


@router.get("/mine/active")
def get_my_active_instance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return the signed-in participant's active machine, if one exists."""
    now = datetime.now(timezone.utc)
    instance = db.query(ChallengeInstance).filter(
        ChallengeInstance.user_id == current_user.id,
        ChallengeInstance.status == "running",
        ChallengeInstance.expires_at > now,
    ).order_by(ChallengeInstance.created_at.desc()).first()

    if not instance:
        return {"instance": None}

    return {
        "instance": {
            "instance_id": instance.id,
            "challenge_id": instance.challenge_id,
            "competition_id": instance.competition_id,
            "status": instance.status,
            "expires_at": instance.expires_at,
        }
    }


@router.get("/{instance_id}")
def get_instance_status(
    instance_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    instance = db.query(ChallengeInstance).filter(
        ChallengeInstance.id == instance_id,
        ChallengeInstance.user_id == current_user.id,
    ).first()
    if not instance:
        raise HTTPException(status_code=404, detail="INSTANCE NOT FOUND")

    now = datetime.now(timezone.utc)
    if instance.status == "running" and instance.expires_at <= now:
        try:
            _manager().stop_instance(instance.docker_container_id)
        finally:
            instance.status = "expired"
            instance.stopped_at = now
            db.commit()

    return {
        "instance_id": instance.id,
        "status": instance.status,
        "challenge_id": instance.challenge_id,
        "competition_id": instance.competition_id,
        "created_at": instance.created_at,
        "expires_at": instance.expires_at,
    }


@router.post("/{instance_id}/stop")
def stop_instance(
    instance_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    instance = db.query(ChallengeInstance).filter(
        ChallengeInstance.id == instance_id,
        ChallengeInstance.user_id == current_user.id,
    ).first()
    if not instance:
        raise HTTPException(status_code=404, detail="INSTANCE NOT FOUND")

    if instance.status == "running":
        try:
            _manager().stop_instance(instance.docker_container_id)
        except Exception as exc:
            raise HTTPException(status_code=503, detail="Could not stop the container") from exc
        instance.status = "stopped"
        instance.stopped_at = datetime.now(timezone.utc)
        db.commit()

    return {"instance_id": instance.id, "status": instance.status}


@router.websocket("/{instance_id}/terminal")
async def instance_terminal(
    websocket: WebSocket,
    instance_id: str,
):
    """Authenticated WebSocket relay to a participant's own Linux shell."""
    # Authenticate with the first WebSocket message rather than putting the
    # bearer token in the URL, where proxy/access logs could record it.
    await websocket.accept()
    try:
        auth_message = await websocket.receive_json()
        token = auth_message.get("token", "")
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload.get("sub", ""))
    except (InvalidTokenError, TypeError, ValueError):
        await websocket.close(code=4401)
        return

    db = session_local()
    docker_socket = None
    try:
        instance = db.query(ChallengeInstance).filter(
            ChallengeInstance.id == instance_id,
            ChallengeInstance.user_id == user_id,
            ChallengeInstance.status == "running",
            ChallengeInstance.expires_at > datetime.now(timezone.utc),
        ).first()
        if not instance:
            await websocket.close(code=4404)
            return

        manager = _manager()
        container = manager.get_container(instance.docker_container_id)
        if container.status != "running":
            await websocket.close(code=4409)
            return

        # Create a non-privileged interactive Bash process inside this one
        # container. The Docker API is never exposed to the browser.
        exec_info = manager.client.api.exec_create(
            container.id,
            cmd=["/bin/bash", "-i"],
            stdin=True,
            stdout=True,
            stderr=True,
            tty=True,
            privileged=False,
            user="ctf",
        )
        docker_socket = manager.client.api.exec_start(
            exec_info["Id"],
            socket=True,
            tty=True,
        )
        await websocket.send_text("\r\nConnected to your isolated Linux machine.\r\n")

        async def forward_output():
            while True:
                # Docker SDK returns a raw socket when socket=True.
                # Raw sockets expose recv(), not file-style read().
                chunk = await asyncio.to_thread(docker_socket.recv, 4096)
                if not chunk:
                    break
                if isinstance(chunk, bytes):
                    await websocket.send_text(chunk.decode("utf-8", errors="replace"))
                else:
                    await websocket.send_text(str(chunk))

        async def forward_input():
            while True:
                message = await websocket.receive()
                if message["type"] == "websocket.disconnect":
                    break
                if message.get("text") is not None:
                    # Send terminal keystrokes through the raw Docker socket.
                    await asyncio.to_thread(docker_socket.sendall, message["text"].encode("utf-8"))
                elif message.get("bytes") is not None:
                    await asyncio.to_thread(docker_socket.sendall, message["bytes"])

        output_task = asyncio.create_task(forward_output())
        input_task = asyncio.create_task(forward_input())
        done, pending = await asyncio.wait(
            {output_task, input_task},
            return_when=asyncio.FIRST_COMPLETED,
        )
        for task in pending:
            task.cancel()
        for task in done:
            task.result()

    except WebSocketDisconnect:
        pass
    except Exception:
        # Keep detailed diagnostics in the backend console without exposing
        # Docker internals, credentials, or host details to the browser.
        logger.exception("Machine terminal relay failed for instance %s", instance_id)
        try:
            if websocket.application_state.value == 1:
                await websocket.send_text("\r\n[Terminal connection closed.]\r\n")
                await websocket.close(code=1011)
        except Exception:
            pass
    finally:
        if docker_socket is not None:
            try:
                docker_socket.close()
            except Exception:
                pass
        db.close()


async def cleanup_expired_instances_loop() -> None:
    """Periodically stop expired or abandoned participant containers."""
    while True:
        await asyncio.sleep(30)
        db = session_local()
        try:
            now = datetime.now(timezone.utc)
            expired = db.query(ChallengeInstance).join(
                Competition, ChallengeInstance.competition_id == Competition.id
            ).join(
                Challenge, ChallengeInstance.challenge_id == Challenge.id
            ).filter(
                ChallengeInstance.status == "running",
                or_(
                    ChallengeInstance.expires_at <= now,
                    Competition.is_cancelled.is_(True),
                    Competition.end_time <= now,
                    Challenge.is_active.is_(False),
                ),
            ).all()
            if not expired:
                continue
            try:
                manager = DockerManager()
            except RuntimeError:
                # Keep records unchanged while Docker Desktop is offline.
                continue
            for instance in expired:
                try:
                    await asyncio.to_thread(
                        manager.stop_instance,
                        instance.docker_container_id,
                    )
                except Exception:
                    # The container may already have been removed manually.
                    pass
                instance.status = "expired"
                instance.stopped_at = now
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()
