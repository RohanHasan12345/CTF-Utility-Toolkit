# ==========================================================
# CTF UTILITY TOOLKIT - COMPETITION ROUTES
# ==========================================================
#
# This file contains API endpoints for creating CTF
# competitions and checking competition status.
#
# Endpoints:
#
#     POST /api/competitions
#     GET  /api/competitions/{competition_id}/status
#
# ==========================================================

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.competition import CompetitionCreateRequest
from app.database.models import (
    User,
    Competition,
    CompetitionParticipants,
    Challenge,
    SolvedChallenge,
    HintUsage,
    ChallengeInstance
)
from app.services.docker_manager import DockerManager
from app.database.connection import get_db
from app.core.auth import get_current_user
# Request validation for editing competitions.
from pydantic import BaseModel
from typing import Optional


router = APIRouter(
    prefix="/competitions",
    tags=["Competitions"]
)

# ==========================================================
# COMPETITION STATUS HELPER
# ==========================================================

def calculate_competition_status(competition, now=None):
    """
    Determine competition status using its dates
    and its cancellation state.
    """

    if now is None:
        now = datetime.now(timezone.utc)

    # Cancellation takes priority over dates.
    if competition.is_cancelled:
        return "CANCELLED"

    if now < competition.start_time:
        return "NOT_STARTED"

    if now >= competition.end_time:
        return "ENDED"

    return "ACTIVE"


# ==========================================================
# CREATE COMPETITION
# ==========================================================
# Creates a new CTF competition.
#
# Only an authenticated administrator can use this endpoint.
# ==========================================================

@router.post("")
async def create_competition(
    data: CompetitionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # CHECK ADMIN PERMISSION
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="ADMINISTRATOR ACCESS REQUIRED"
        )

    # VALIDATE COMPETITION TIME
    if data.end_time <= data.start_time:
        raise HTTPException(
            status_code=400,
            detail="END TIME MUST BE AFTER START TIME"
        )

    # ------------------------------------------------------
    # CREATE COMPETITION
    # ------------------------------------------------------
    # These names MUST match the attributes defined inside
    # the SQLAlchemy Competition model.
    # ------------------------------------------------------

    new_competition = Competition(
        name=data.name,
        description=data.description,
        start_time=data.start_time,
        end_time=data.end_time,
        is_active=False,
        is_cancelled=False
    )

    db.add(new_competition)
    db.commit()
    db.refresh(new_competition)

    return {
        "message": "COMPETITION SUCCESSFULLY CREATED",
        "competition": {
            "id": new_competition.id,
            "name": new_competition.name,
            "description": new_competition.description,
            "start_time": new_competition.start_time,
            "end_time": new_competition.end_time
        }
    }


# ==========================================================
# GET COMPETITION STATUS
# ==========================================================
# Returns the current state of a competition:
#
#     NOT_STARTED → current time is before start_time
#     ACTIVE      → current time is between start and end
#     ENDED       → current time is after end_time
#
# The frontend will later use this information for:
#
#     - Competition access
#     - Countdown timer
#     - Enabling/disabling submissions
#     - Showing competition state
#
# ==========================================================

@router.get("/{competition_id}/status")
async def get_competition_status(
    competition_id: int,
    db: Session = Depends(get_db)
):
    # ------------------------------------------------------
    # FIND THE COMPETITION
    # ------------------------------------------------------

    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    # If the competition does not exist, return 404.
    if not competition:
        raise HTTPException(
            status_code=404,
            detail="Competition not found"
        )

    # ------------------------------------------------------
    # GET CURRENT UTC TIME
    # ------------------------------------------------------

    now = datetime.now(timezone.utc)

    # Determine the current competition status.
    status = calculate_competition_status(competition, now)

    return {
        "competition_id": competition.id,
        "name": competition.name,
        "status": status,
        "start_time": competition.start_time,
        "end_time": competition.end_time,
        "is_cancelled": competition.is_cancelled,
        "current_time": now
    }
# ==========================================================
# JOIN COMPETITION
# ==========================================================
# Allows a logged-in user to join a competition.
#
# When a user joins:
#
#     User
#       ↓
# Competition Participant
#       ↓
# Score = 0
#
# The user must be authenticated before joining.
# ==========================================================

@router.post("/{competition_id}/join")
async def join_competition(
    competition_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # ------------------------------------------------------
    # FIND THE COMPETITION
    # ------------------------------------------------------

    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    # If the competition does not exist, stop here.
    if not competition:
        raise HTTPException(
            status_code=404,
            detail="Competition not found"
        )

    # ------------------------------------------------------
    # CHECK WHETHER JOINING IS ALLOWED
    # ------------------------------------------------------


    # Check competition status.
    status = calculate_competition_status(competition)

    # Users cannot join ended or cancelled competitions.
    if status in ["ENDED", "CANCELLED"]:
        raise HTTPException(
            status_code=400,
            detail=f"CANNOT JOIN A {status} COMPETITION"
        )

    # ------------------------------------------------------
    # CHECK IF USER ALREADY JOINED
    # ------------------------------------------------------
    # We don't want the same user to create multiple
    # participant records for the same competition.
    # ------------------------------------------------------

    existing_participant = (
        db.query(CompetitionParticipants)
        .filter(
            CompetitionParticipants.user_id == current_user.id,
            CompetitionParticipants.competition_id == competition_id
        )
        .first()
    )

    if existing_participant:
        raise HTTPException(
            status_code=400,
            detail="You have already joined this competition"
        )

    # ------------------------------------------------------
    # CREATE PARTICIPANT RECORD
    # ------------------------------------------------------
    # The initial score is 0.
    # As the user solves challenges, this score will increase.
    # ------------------------------------------------------

    participant = CompetitionParticipants(
        user_id=current_user.id,
        competition_id=competition_id,
        score=0
    )

    db.add(participant)
    db.commit()
    db.refresh(participant)

    # ------------------------------------------------------
    # RETURN JOIN INFORMATION
    # ------------------------------------------------------

    return {
        "message": "Successfully joined competition",
        "participant": {
            "id": participant.id,
            "user_id": participant.user_id,
            "competition_id": participant.competition_id,
            "score": participant.score
        }
    }


# ==========================================================
# CHECK COMPETITION MEMBERSHIP
# ==========================================================
# Checks whether the currently logged-in user has already
# joined a particular competition.
#
# This endpoint does NOT create a participant record.
# It only checks the database and returns the result.
#
# Endpoint:
#     GET /api/competitions/{competition_id}/membership
# ==========================================================

@router.get("/{competition_id}/membership")
async def check_competition_membership(
    competition_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # ------------------------------------------------------
    # CHECK THAT THE COMPETITION EXISTS
    # ------------------------------------------------------

    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(
            status_code=404,
            detail="COMPETITION NOT FOUND"
        )

    # ------------------------------------------------------
    # CHECK WHETHER THE USER HAS JOINED
    # ------------------------------------------------------

    participant = (
        db.query(CompetitionParticipants)
        .filter(
            CompetitionParticipants.user_id == current_user.id,
            CompetitionParticipants.competition_id == competition_id
        )
        .first()
    )

    # ------------------------------------------------------
    # RETURN MEMBERSHIP INFORMATION
    # ------------------------------------------------------

    if participant:
        return {
            "competition_id": competition_id,
            "joined": True,
            "score": participant.score
        }

    return {
        "competition_id": competition_id,
        "joined": False,
        "score": None
    }



# ==========================================================
# GET COMPETITION LEADERBOARD
# ==========================================================
#
# Returns participants ordered by:
#   1. Highest score first
#   2. Earlier solve time first when scores are equal
#
# Example:
#
#     GET /api/competitions/1/leaderboard
# ==========================================================

@router.get("/{competition_id}/leaderboard")
async def get_leaderboard(
    competition_id: int,
    db: Session = Depends(get_db)
):

    # ------------------------------------------------------
    # CHECK THAT THE COMPETITION EXISTS
    # ------------------------------------------------------
    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(
            status_code=404,
            detail="COMPETITION NOT FOUND"
        )

    # ------------------------------------------------------
    # GET ALL PARTICIPANTS
    # ------------------------------------------------------
    participants = (
        db.query(CompetitionParticipants, User)
        .join(
            User,
            CompetitionParticipants.user_id == User.id
        )
        .filter(
            CompetitionParticipants.competition_id == competition_id
        )
        .all()
    )

    # ------------------------------------------------------
    # CALCULATE TOTAL SCORE
    # ------------------------------------------------------
    # We first create the basic leaderboard data.
    leaderboard = []

    for participant, user in participants:
        leaderboard.append({
            "username": user.username,
            "score": participant.score
        })

    # ------------------------------------------------------
    # SORT BY SCORE
    # ------------------------------------------------------
    # Highest score comes first.
    leaderboard.sort(
        key=lambda player: player["score"],
        reverse=True
    )

    # ------------------------------------------------------
    # ADD RANK
    # ------------------------------------------------------
    for index, player in enumerate(leaderboard, start=1):
        player["rank"] = index

    # ------------------------------------------------------
    # RETURN LEADERBOARD
    # ------------------------------------------------------
    return {
        "competition_id": competition_id,
        "leaderboard": leaderboard
    }

# ==========================================================
# GET CURRENT COMPETITION
# ==========================================================
# Returns the competition that is currently active.
#
# If no competition is currently running, it returns the
# most relevant upcoming competition.
# ==========================================================

@router.get("/current")
async def get_current_competition(
    db: Session = Depends(get_db)
):
    # ------------------------------------------------------
    # GET CURRENT TIME
    # ------------------------------------------------------
    now = datetime.now(timezone.utc)

    # ------------------------------------------------------
    # FIRST: LOOK FOR AN ACTIVE COMPETITION
    # ------------------------------------------------------
    # A competition is active when:
    #
    # start_time <= now < end_time
    #
    # We order by start_time so that if multiple competitions
    # overlap, the one that started most recently is selected.
    # ------------------------------------------------------

    active_competition = (
        db.query(Competition)
        .filter(
            Competition.is_cancelled == False,
            Competition.start_time <= now,
            Competition.end_time > now
        )
        .order_by(Competition.start_time.desc())
        .first()
    )

    if active_competition:
        return {
            "competition": {
                "id": active_competition.id,
                "name": active_competition.name,
                "description": active_competition.description,
                "start_time": active_competition.start_time,
                "end_time": active_competition.end_time,
                "status": calculate_competition_status(
                active_competition,
                now
            )
            }
        }

    # ------------------------------------------------------
    # IF NOTHING IS ACTIVE:
    # FIND THE NEXT UPCOMING COMPETITION
    # ------------------------------------------------------

    upcoming_competition = (
        db.query(Competition)
        .filter(
            Competition.is_cancelled == False,
            Competition.start_time > now
        )
        .order_by(Competition.start_time.asc())
        .first()
    )

    if upcoming_competition:
        return {
            "competition": {
                "id": upcoming_competition.id,
                "name": upcoming_competition.name,
                "description": upcoming_competition.description,
                "start_time": upcoming_competition.start_time,
                "end_time": upcoming_competition.end_time,
                "status": calculate_competition_status(
                upcoming_competition,
                now
            )
            }
        }

    # ------------------------------------------------------
    # NO ACTIVE OR UPCOMING COMPETITION
    # ------------------------------------------------------

    return {
        "competition": None,
        "message": "NO ACTIVE OR UPCOMING COMPETITION"
    }

# ==========================================================
# COMPETITION UPDATE REQUEST
# ==========================================================

class CompetitionUpdateRequest(BaseModel):
    # Every field is optional so the admin can update only
    # the information they want to change.
    name: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


# ==========================================================
# ADMIN: GET ALL COMPETITIONS
# ==========================================================

@router.get("")
async def get_all_competitions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only administrators can manage competitions.
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="ADMIN ACCESS REQUIRED"
        )

    # Retrieve all competitions.
    competitions = (
        db.query(Competition)
        .order_by(Competition.id.desc())
        .all()
    )

    now = datetime.now(timezone.utc)

    result = []

    # Process each competition individually.
    for competition in competitions:

        # Calculate its current status.
        status = calculate_competition_status(
            competition,
            now
        )

        result.append({
            "id": competition.id,
            "name": competition.name,
            "description": competition.description,
            "start_time": competition.start_time,
            "end_time": competition.end_time,
            "is_active": competition.is_active,
            "is_cancelled": competition.is_cancelled,
            "status": status
        })

    return {
        "competitions": result
    }

# ==========================================================
# ADMIN: EDIT COMPETITION
# ==========================================================

@router.put("/{competition_id}")
async def update_competition(
    competition_id: int,
    data: CompetitionUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="ADMIN ACCESS REQUIRED")

    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(status_code=404, detail="COMPETITION NOT FOUND")

    # Get only fields actually supplied by the frontend.
    updates = data.dict(exclude_unset=True)

    # Validate the final dates, including unchanged dates.
    new_start = updates.get("start_time", competition.start_time)
    new_end = updates.get("end_time", competition.end_time)

    if new_end <= new_start:
        raise HTTPException(
            status_code=400,
            detail="END TIME MUST BE AFTER START TIME"
        )

    # Apply the supplied changes.
    for field, value in updates.items():
        if isinstance(value, str) and not value.strip():
            raise HTTPException(
                status_code=400,
                detail=f"{field.upper()} CANNOT BE EMPTY"
            )
        setattr(competition, field, value)

    db.commit()
    db.refresh(competition)

    return {
        "message": "COMPETITION UPDATED SUCCESSFULLY",
        "competition": {
            "id": competition.id,
            "name": competition.name,
            "description": competition.description,
            "start_time": competition.start_time,
            "end_time": competition.end_time
        }
    }


# ==========================================================
# ADMIN: DELETE COMPETITION
# ==========================================================

@router.delete("/{competition_id}")
async def delete_competition(
    competition_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="ADMIN ACCESS REQUIRED")

    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(status_code=404, detail="COMPETITION NOT FOUND")

    try:
        # Stop all participant machines before removing competition data.
        instances = db.query(ChallengeInstance).filter(
            ChallengeInstance.competition_id == competition_id
        ).all()
        if instances:
            manager = DockerManager()
            for instance in instances:
                manager.stop_instance(instance.docker_container_id)
            db.query(ChallengeInstance).filter(
                ChallengeInstance.competition_id == competition_id
            ).delete(synchronize_session=False)

        # Find all challenges belonging to this competition.
        challenges = (
            db.query(Challenge)
            .filter(Challenge.competition_id == competition_id)
            .all()
        )

        challenge_ids = [challenge.id for challenge in challenges]

        # Delete hint usage records before deleting challenges.
        if challenge_ids:
            db.query(HintUsage).filter(
                HintUsage.challenge_id.in_(challenge_ids)
            ).delete(synchronize_session=False)

            # Delete solve history before deleting challenges.
            db.query(SolvedChallenge).filter(
                SolvedChallenge.challenge_id.in_(challenge_ids)
            ).delete(synchronize_session=False)

        # Delete participant score records.
        db.query(CompetitionParticipants).filter(
            CompetitionParticipants.competition_id == competition_id
        ).delete(synchronize_session=False)

        # Delete challenges.
        db.query(Challenge).filter(
            Challenge.competition_id == competition_id
        ).delete(synchronize_session=False)

        # Delete the competition last.
        db.delete(competition)

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="COMPETITION COULD NOT BE DELETED"
        )

    return {
        "message": "COMPETITION AND ITS RELATED RECORDS DELETED",
        "competition_id": competition_id
    }

# ==========================================================
# ADMIN: CANCEL OR RESTORE COMPETITION
# ==========================================================
#
# PATCH /api/competitions/{competition_id}/cancellation
#
# is_cancelled = True  -> Cancel competition
# is_cancelled = False -> Restore competition
#
# ==========================================================

class CompetitionCancellationRequest(BaseModel):
    is_cancelled: bool


@router.patch("/{competition_id}/cancellation")
async def update_competition_cancellation(
    competition_id: int,
    data: CompetitionCancellationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only administrators can change competition status.
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="ADMIN ACCESS REQUIRED"
        )

    # Find the competition.
    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(
            status_code=404,
            detail="COMPETITION NOT FOUND"
        )

    # Save the cancellation state.
    competition.is_cancelled = data.is_cancelled

    db.commit()
    db.refresh(competition)

    # Calculate the resulting status.
    status = calculate_competition_status(competition)

    return {
        "message": (
            "COMPETITION CANCELLED"
            if competition.is_cancelled
            else "COMPETITION RESTORED"
        ),
        "competition_id": competition.id,
        "is_cancelled": competition.is_cancelled,
        "status": status
    }
