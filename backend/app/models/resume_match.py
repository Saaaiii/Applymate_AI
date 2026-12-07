
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    UniqueConstraint
)

from app.database.database import Base


class ResumeMatch(Base):
    __tablename__ = "resume_matches"

    __table_args__ = (
        UniqueConstraint(
            "resume_id",
            "job_id",
            name="unique_resume_job_match"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        nullable=False
    )

    job_id = Column(
        Integer,
        ForeignKey("jobs.id"),
        nullable=False
    )

    match_data = Column(JSON, nullable=False)

    matching_version = Column(Integer, default=1, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
