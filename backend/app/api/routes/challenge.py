
# ==========================================================
# CTF UTILITY TOOLKIT - CHALLENGE ROUTES
# ==========================================================
#
# This file contains API endpoints related to CTF challenges.
#
# Endpoints:
#
#     POST /api/challenges
#         Create a new challenge (admin only)
#
#     GET /api/challenges/competition/{competition_id}
#         Get all challenges belonging to a competition
#
#     POST /api/challenges/{challenge_id}/hint
#         Reveal a hint and apply its penalty once
#
#     POST /api/challenges/submit
#         Submit a flag for a challenge
# ==========================================================

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.challenge import ChallengeCreateRequest, FlagSubmissionRequest
from app.core.auth import get_current_user
from app.database.connection import get_db

from app.database.models import (
    User,
    Challenge,
    Competition,
    SolvedChallenge,
    CompetitionParticipants,
    HintUsage
)

from app.core.flag import hash_flag, verify_flag
from datetime import datetime, timezone
# Request validation for challenge editing.
from pydantic import BaseModel
from typing import Optional


# ==========================================================
# ROUTER
# ==========================================================

router = APIRouter(
    prefix="/challenges",
    tags=["Challenges"]
)


# ==========================================================
# CREATE CHALLENGE
# ==========================================================

@router.post("")
async def create_challenge(
    data: ChallengeCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # ------------------------------------------------------
    # CHECK ADMIN PERMISSION
    # ------------------------------------------------------
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="ADMINISTRATOR ACCESS IS REQUIRED"
        )

    # ------------------------------------------------------
    # CHECK THAT THE COMPETITION EXISTS
    # ------------------------------------------------------
    competition = (
        db.query(Competition)
        .filter(Competition.id == data.competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(
            status_code=404,
            detail="COMPETITION NOT FOUND"
        )

    # ------------------------------------------------------
    # HASH THE FLAG
    # ------------------------------------------------------
    # We store the hash instead of the original flag.
    flag_hash = hash_flag(data.flag)

    # ------------------------------------------------------
    # CREATE CHALLENGE OBJECT
    # ------------------------------------------------------
    new_challenge = Challenge(
        competition_id=data.competition_id,
        challenge_name=data.challenge_name,
        challenge_description=data.challenge_description,
        category=data.category,
        difficulty=data.difficulty,
        points=data.points,
        flag_hash=flag_hash,
        hint=data.hint,
        hint_penalty=data.hint_penalty,
        is_active=True
    )

    # ------------------------------------------------------
    # SAVE CHALLENGE
    # ------------------------------------------------------
    db.add(new_challenge)
    db.commit()
    db.refresh(new_challenge)

    # ------------------------------------------------------
    # RETURN CREATED CHALLENGE
    # ------------------------------------------------------
    # Never return the flag or flag_hash.
    return {
        "message": "CHALLENGE CREATED SUCCESSFULLY",
        "challenge": {
            "id": new_challenge.id,
            "competition": new_challenge.competition_id,
            "name": new_challenge.challenge_name,
            "category": new_challenge.category,
            "difficulty": new_challenge.difficulty,
            "points": new_challenge.points
        }
    }


# ==========================================================
# GET CHALLENGES FOR A COMPETITION
# ==========================================================

@router.get("/competition/{competition_id}")
async def get_competition_challenges(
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
    # GET ACTIVE CHALLENGES
    # ------------------------------------------------------
    challenges = (
        db.query(Challenge)
        .filter(
            Challenge.competition_id == competition_id,
            Challenge.is_active == True
        )
        .order_by(Challenge.id)
        .all()
    )

    # ------------------------------------------------------
    # RETURN SAFE CHALLENGE INFORMATION
    # ------------------------------------------------------
    # Never expose the flag hash or hint in this endpoint.
    return {
        "competition_id": competition_id,
        "challenges": [
            {
                "id": challenge.id,
                "name": challenge.challenge_name,
                "description": challenge.challenge_description,
                "category": challenge.category,
                "difficulty": challenge.difficulty,
                "points": challenge.points,

                # Check whether the current user solved it.
                "solved": (
                    db.query(SolvedChallenge)
                    .filter(
                        SolvedChallenge.user_id == current_user.id,
                        SolvedChallenge.challenge_id == challenge.id
                    )
                    .first()
                    is not None
                )
            }
            for challenge in challenges
        ]
    }


# ==========================================================
# REVEAL CHALLENGE HINT
# ==========================================================
#
# Example:
#
#     POST /api/challenges/5/hint
#
# This endpoint:
#
# 1. Checks that the challenge exists.
# 2. Checks that the competition is running.
# 3. Checks that the player joined the competition.
# 4. Checks that the challenge is not already solved.
# 5. Reveals the hint.
# 6. Deducts the penalty only once per user/challenge.
# ==========================================================

@router.post("/{challenge_id}/hint")
async def reveal_hint(
    challenge_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # ------------------------------------------------------
    # FIND THE CHALLENGE
    # ------------------------------------------------------
    challenge = (
        db.query(Challenge)
        .filter(
            Challenge.id == challenge_id,
            Challenge.is_active == True
        )
        .first()
    )

    if not challenge:
        raise HTTPException(
            status_code=404,
            detail="CHALLENGE NOT FOUND"
        )

    # ------------------------------------------------------
    # FIND THE COMPETITION
    # ------------------------------------------------------
    competition = (
        db.query(Competition)
        .filter(Competition.id == challenge.competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(
            status_code=404,
            detail="COMPETITION NOT FOUND"
        )

    # ------------------------------------------------------
    # CHECK COMPETITION TIME
    # ------------------------------------------------------
    now = datetime.now(timezone.utc)
    # A cancelled competition cannot reveal hints.
    if competition.is_cancelled:
        raise HTTPException(
            status_code=400,
            detail="COMPETITION HAS BEEN CANCELLED"
        )

    if now < competition.start_time:
        raise HTTPException(
            status_code=400,
            detail="COMPETITION HAS NOT STARTED"
        )

    if now >= competition.end_time:
        raise HTTPException(
            status_code=400,
            detail="COMPETITION HAS ENDED"
        )

    # ------------------------------------------------------
    # CHECK WHETHER THE PLAYER JOINED
    # ------------------------------------------------------
    participant = (
        db.query(CompetitionParticipants)
        .filter(
            CompetitionParticipants.user_id == current_user.id,
            CompetitionParticipants.competition_id == challenge.competition_id
        )
        .first()
    )

    if not participant:
        raise HTTPException(
            status_code=400,
            detail="YOU HAVE NOT JOINED THIS COMPETITION"
        )

    # ------------------------------------------------------
    # CHECK WHETHER A HINT EXISTS
    # ------------------------------------------------------
    if not challenge.hint:
        raise HTTPException(
            status_code=404,
            detail="NO HINT AVAILABLE FOR THIS CHALLENGE"
        )

    # ------------------------------------------------------
    # CHECK WHETHER THE CHALLENGE IS ALREADY SOLVED
    # ------------------------------------------------------
    existing_solve = (
        db.query(SolvedChallenge)
        .filter(
            SolvedChallenge.user_id == current_user.id,
            SolvedChallenge.challenge_id == challenge.id
        )
        .first()
    )

    if existing_solve:
        raise HTTPException(
            status_code=400,
            detail="YOU HAVE ALREADY SOLVED THIS CHALLENGE"
        )

    # ------------------------------------------------------
    # CHECK WHETHER THE HINT WAS ALREADY USED
    # ------------------------------------------------------
    existing_hint = (
        db.query(HintUsage)
        .filter(
            HintUsage.user_id == current_user.id,
            HintUsage.challenge_id == challenge.id
        )
        .first()
    )

    # If the player already used this hint, show it again
    # without applying another penalty.
    if existing_hint:
        return {
            "message": "HINT ALREADY REVEALED",
            "challenge_id": challenge.id,
            "hint": challenge.hint,
            "penalty_applied": 0,
            "total_score": participant.score,
            "already_used": True
        }

    # ------------------------------------------------------
    # CALCULATE AND APPLY THE PENALTY
    # ------------------------------------------------------
    # The score cannot go below zero.
    penalty = min(
        challenge.hint_penalty,
        participant.score
    )

    participant.score -= penalty

    # ------------------------------------------------------
    # RECORD HINT USAGE
    # ------------------------------------------------------
    # HintUsage has a unique constraint on user_id and
    # challenge_id to prevent duplicate usage records.
    hint_record = HintUsage(
        user_id=current_user.id,
        challenge_id=challenge.id,
        competition_id=challenge.competition_id,
        used_at=now
    )

    db.add(hint_record)

    # ------------------------------------------------------
    # SAVE THE PENALTY AND HINT USAGE
    # ------------------------------------------------------
    db.commit()

    # ------------------------------------------------------
    # RETURN THE HINT
    # ------------------------------------------------------
    return {
        "message": "HINT REVEALED SUCCESSFULLY",
        "challenge_id": challenge.id,
        "hint": challenge.hint,
        "penalty_applied": penalty,
        "total_score": participant.score,
        "already_used": False
    }


# ==========================================================
# SUBMIT FLAG
# ==========================================================

@router.post("/submit")
async def submit_flag(
    data: FlagSubmissionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # ------------------------------------------------------
    # FIND THE CHALLENGE
    # ------------------------------------------------------
    # Find an existing active challenge.
    challenge = (
        db.query(Challenge)
        .filter(
            Challenge.id == data.challenge_id,
            Challenge.is_active == True
        )
        .first()
    )

    if not challenge:
        raise HTTPException(
            status_code=404,
            detail="CHALLENGE NOT FOUND"
        )

    # ------------------------------------------------------
    # FIND THE COMPETITION
    # ------------------------------------------------------
    competition = (
        db.query(Competition)
        .filter(Competition.id == challenge.competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(
            status_code=404,
            detail="COMPETITION NOT FOUND"
        )

    # ------------------------------------------------------
    # CHECK COMPETITION TIME
    # ------------------------------------------------------
    now = datetime.now(timezone.utc)
    # Reject submissions if the competition was cancelled.
    if competition.is_cancelled:
        raise HTTPException(
            status_code=400,
            detail="COMPETITION HAS BEEN CANCELLED"
        )

    if now < competition.start_time:
        raise HTTPException(
            status_code=400,
            detail="COMPETITION HAS NOT STARTED"
        )

    if now >= competition.end_time:
        raise HTTPException(
            status_code=400,
            detail="COMPETITION HAS ENDED"
        )

    # ------------------------------------------------------
    # CHECK WHETHER THE PLAYER ALREADY SOLVED IT
    # ------------------------------------------------------
    existing_solve = (
        db.query(SolvedChallenge)
        .filter(
            SolvedChallenge.user_id == current_user.id,
            SolvedChallenge.challenge_id == challenge.id
        )
        .first()
    )

    if existing_solve:
        raise HTTPException(
            status_code=400,
            detail="CHALLENGE ALREADY SOLVED"
        )

    # ------------------------------------------------------
    # CHECK COMPETITION PARTICIPATION
    # ------------------------------------------------------
    participant = (
        db.query(CompetitionParticipants)
        .filter(
            CompetitionParticipants.user_id == current_user.id,
            CompetitionParticipants.competition_id == challenge.competition_id
        )
        .first()
    )

    if not participant:
        raise HTTPException(
            status_code=400,
            detail="YOU HAVE NOT JOINED THIS COMPETITION"
        )

    # ------------------------------------------------------
    # VERIFY THE SUBMITTED FLAG
    # ------------------------------------------------------
    if not verify_flag(data.flag, challenge.flag_hash):
        return {
            "correct": False,
            "message": "INCORRECT FLAG"
        }

    # ------------------------------------------------------
    # CREATE SOLVE RECORD
    # ------------------------------------------------------
    solve = SolvedChallenge(
        user_id=current_user.id,
        challenge_id=challenge.id,
        competition_id=challenge.competition_id,
        solved_at=datetime.now(timezone.utc),
        points_awarded=challenge.points
    )

    db.add(solve)

    # ------------------------------------------------------
    # ADD CHALLENGE POINTS
    # ------------------------------------------------------
    participant.score += challenge.points

    # ------------------------------------------------------
    # SAVE EVERYTHING TO POSTGRESQL
    # ------------------------------------------------------
    db.commit()

    return {
        "correct": True,
        "message": "CORRECT FLAG",
        "challenge_id": challenge.id,
        "points_awarded": challenge.points,
        "total_score": participant.score
    }

# ==========================================================
# CHALLENGE UPDATE REQUEST
# ==========================================================

class ChallengeUpdateRequest(BaseModel):
    # All fields are optional.
    challenge_name: Optional[str] = None
    challenge_description: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[str] = None
    points: Optional[int] = None
    flag: Optional[str] = None
    hint: Optional[str] = None
    hint_penalty: Optional[int] = None


# ==========================================================
# CHALLENGE STATUS REQUEST
# ==========================================================

class ChallengeStatusRequest(BaseModel):
    is_active: bool


# ==========================================================
# ADMIN: GET ALL CHALLENGES FOR A COMPETITION
# ==========================================================

@router.get("/admin/{competition_id}")
async def get_admin_challenges(
    competition_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="ADMIN ACCESS REQUIRED")

    # Confirm the competition exists.
    competition = (
        db.query(Competition)
        .filter(Competition.id == competition_id)
        .first()
    )

    if not competition:
        raise HTTPException(status_code=404, detail="COMPETITION NOT FOUND")

    # Unlike the participant endpoint, this includes inactive challenges.
    challenges = (
        db.query(Challenge)
        .filter(Challenge.competition_id == competition_id)
        .order_by(Challenge.id)
        .all()
    )

    return {
        "competition_id": competition_id,
        "challenges": [
            {
                "id": challenge.id,
                "competition_id": challenge.competition_id,
                "name": challenge.challenge_name,
                "description": challenge.challenge_description,
                "category": challenge.category,
                "difficulty": challenge.difficulty,
                "points": challenge.points,
                "hint": challenge.hint,
                "hint_penalty": challenge.hint_penalty,
                "is_active": challenge.is_active
            }
            for challenge in challenges
        ]
    }


# ==========================================================
# ADMIN: EDIT CHALLENGE
# ==========================================================

@router.put("/{challenge_id}")
async def update_challenge(
    challenge_id: int,
    data: ChallengeUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="ADMIN ACCESS REQUIRED")

    challenge = (
        db.query(Challenge)
        .filter(Challenge.id == challenge_id)
        .first()
    )

    if not challenge:
        raise HTTPException(status_code=404, detail="CHALLENGE NOT FOUND")

    # Get only fields provided in the request.
    updates = data.dict(exclude_unset=True)

    # Validate text fields.
    text_fields = [
        "challenge_name",
        "challenge_description",
        "category",
        "difficulty"
    ]

    for field in text_fields:
        if field in updates:
            value = updates[field]

            if value is None or not value.strip():
                raise HTTPException(
                    status_code=400,
                    detail=f"{field.upper()} CANNOT BE EMPTY"
                )

    # Validate points and hint penalty.
    if "points" in updates:
        if updates["points"] is None or updates["points"] <= 0:
            raise HTTPException(
                status_code=400,
                detail="POINTS MUST BE GREATER THAN ZERO"
            )

    if "hint_penalty" in updates:
        if updates["hint_penalty"] is None or updates["hint_penalty"] < 0:
            raise HTTPException(
                status_code=400,
                detail="HINT PENALTY CANNOT BE NEGATIVE"
            )

    # Never allow an empty flag to replace the existing flag.
    if "flag" in updates:
        new_flag = updates.pop("flag")

        if new_flag is not None:
            if not new_flag.strip():
                raise HTTPException(
                    status_code=400,
                    detail="FLAG CANNOT BE EMPTY"
                )

            # Store only the secure hash, never the plaintext flag.
            challenge.flag_hash = hash_flag(new_flag)

    # Apply all other supplied changes.
    for field, value in updates.items():
        setattr(challenge, field, value)

    db.commit()
    db.refresh(challenge)

    return {
        "message": "CHALLENGE UPDATED SUCCESSFULLY",
        "challenge": {
            "id": challenge.id,
            "name": challenge.challenge_name,
            "category": challenge.category,
            "difficulty": challenge.difficulty,
            "points": challenge.points,
            "is_active": challenge.is_active
        }
    }


# ==========================================================
# ADMIN: ACTIVATE OR DEACTIVATE CHALLENGE
# ==========================================================

@router.patch("/{challenge_id}/status")
async def update_challenge_status(
    challenge_id: int,
    data: ChallengeStatusRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="ADMIN ACCESS REQUIRED")

    challenge = (
        db.query(Challenge)
        .filter(Challenge.id == challenge_id)
        .first()
    )

    if not challenge:
        raise HTTPException(status_code=404, detail="CHALLENGE NOT FOUND")

    challenge.is_active = data.is_active

    db.commit()
    db.refresh(challenge)

    return {
        "message": (
            "CHALLENGE ACTIVATED"
            if challenge.is_active
            else "CHALLENGE DEACTIVATED"
        ),
        "challenge_id": challenge.id,
        "is_active": challenge.is_active
    }


# ==========================================================
# ADMIN: DELETE CHALLENGE
# ==========================================================

@router.delete("/{challenge_id}")
async def delete_challenge(
    challenge_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="ADMIN ACCESS REQUIRED")

    challenge = (
        db.query(Challenge)
        .filter(Challenge.id == challenge_id)
        .first()
    )

    if not challenge:
        raise HTTPException(status_code=404, detail="CHALLENGE NOT FOUND")

    try:
        # Remove hint history first.
        db.query(HintUsage).filter(
            HintUsage.challenge_id == challenge_id
        ).delete(synchronize_session=False)

        # Remove points previously awarded for this challenge.
        solve_records = (
            db.query(SolvedChallenge)
            .filter(SolvedChallenge.challenge_id == challenge_id)
            .all()
        )

        for solve in solve_records:
            participant = (
                db.query(CompetitionParticipants)
                .filter(
                    CompetitionParticipants.user_id == solve.user_id,
                    CompetitionParticipants.competition_id == solve.competition_id
                )
                .first()
            )

            if participant:
                participant.score -= solve.points_awarded

        # Now remove the solve history.
        db.query(SolvedChallenge).filter(
            SolvedChallenge.challenge_id == challenge_id
        ).delete(synchronize_session=False)

        # Finally, delete the challenge.
        db.delete(challenge)

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="CHALLENGE COULD NOT BE DELETED"
        )

    return {
        "message": "CHALLENGE AND ITS RELATED RECORDS DELETED",
        "challenge_id": challenge_id
    }