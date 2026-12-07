from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON
)

from app.database.database import Base


class ResumeOptimization(Base):
    __tablename__ = "resume_optimizations"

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

    optimization_data = Column(JSON, nullable=False)

    optimization_version = Column(
        Integer,
        default=1,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
