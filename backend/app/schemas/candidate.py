from pydantic import BaseModel, ConfigDict, Field


class CandidateProfileCreate(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    professional_summary: str | None = None
    skills: list[str] = Field(default_factory=list)


class CandidateProfileUpdate(BaseModel):
    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    professional_summary: str | None = None
    skills: list[str] | None = None


class CandidateProfileResponse(CandidateProfileCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
