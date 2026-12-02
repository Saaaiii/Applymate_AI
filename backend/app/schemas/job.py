from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    job_title: str = Field(min_length=1, max_length=200)
    company_name: str | None = None
    location: str | None = None
    source_url: str | None = None
    job_description: str = Field(min_length=20)


class JobResponse(JobCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

