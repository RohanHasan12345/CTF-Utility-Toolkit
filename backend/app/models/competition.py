# ==========================================================
# CTF UTILITY TOOLKIT - COMPETITION REQUEST MODELS
# ==========================================================
#
# These Pydantic models define the data accepted by the
# competition API.
# ==========================================================
from pydantic import BaseModel, Field
from datetime import datetime

class CompetitionCreateRequest(BaseModel):
    name: str = Field(min_length=1,max_length=100)
    description: str = Field(min_length=1,max_length=500)
    start_time: datetime
    end_time: datetime