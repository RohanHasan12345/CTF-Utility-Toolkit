# ==========================================================
# CTF UTILITY TOOLKIT - CHALLENGE REQUEST MODELS
# ==========================================================
#
# These Pydantic models define the data that the API accepts
# when an admin creates a CTF challenge.
#
# Pydantic automatically validates the incoming JSON.
# ==========================================================
from pydantic import BaseModel, Field

class ChallengeCreateRequest(BaseModel):
    competition_id: int

    challenge_name: str = Field(min_length=1,max_length=150)

    challenge_description: str = Field(min_length=1,max_length=2000)

    category: str = Field(min_length=1,max_length=50)

    difficulty:str = Field(min_length=1,max_length=20)

    points: int = Field(gt=0)

    # The correct flag entered by the admin.
    #
    # IMPORTANT:
    # This will NOT be stored directly in PostgreSQL.
    # The API will hash it first.
    flag: str | None = Field(default=None, min_length=1)

    hint: str | None = Field(default=None, max_length=1000)

    hint_penalty: int = Field(default=0, ge=0)

    # Machine challenges use a prepared, allow-listed Docker image.
    machine_enabled: bool = False
    machine_image: str | None = None
    instance_ttl_minutes: int = Field(default=120, ge=5, le=240)


class FlagSubmissionRequest(BaseModel):
    challenge_id: int
    flag: str = Field(min_length=1)
    instance_id: str | None = None
