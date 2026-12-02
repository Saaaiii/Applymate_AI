from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    id: int
    candidate_profile_id: int
    title: str
    original_filename: str
    file_type: str
    is_master: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
