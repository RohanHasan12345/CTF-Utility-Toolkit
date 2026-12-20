# ==========================================================
# MACHINE CHALLENGE INSTANCE ROUTES
# ==========================================================
# Participants can start, inspect and stop only their own
# machine. Docker itself remains private to the backend.
# ==========================================================

from datetime import datetime, timedelta, timezone
from uuid import uuid4
import secrets
import string

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.flag import hash_flag
from app.database.connection import get_db
from app.database.models import (
    Challenge, ChallengeInstance, Competition,
    CompetitionParticipants, User
)
from app.services.docker_manager import DockerManager

router = APIRouter(prefix="/instances", tags=["Machine Instances"])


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
