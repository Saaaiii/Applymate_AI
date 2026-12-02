from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ParsedResumeResponse(BaseModel):
    id: int
    resume_id: int
    parsed_data: dict[str, Any]
    parser_version: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)