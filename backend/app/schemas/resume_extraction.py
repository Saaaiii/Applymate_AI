from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResumeExtractionResponse(BaseModel):
    id: int
    resume_id: int
    extracted_text: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)