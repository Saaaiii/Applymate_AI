from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    candidate_profile_id = Column(
        Integer,
        ForeignKey("candidate_profiles.id"),
        nullable=False
    )

    title = Column(String(200), nullable=False)
    original_filename = Column(String(255), nullable=False)
    stored_path = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)

    is_master = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    versions = relationship(
        "ResumeVersion",
        back_populates="resume",
        cascade="all, delete-orphan"
    )


class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        nullable=False
    )

    version_type = Column(String(30), nullable=False)
    job_title = Column(String(200), nullable=True)
    company_name = Column(String(200), nullable=True)

    content_text = Column(Text, nullable=True)
    file_path = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    resume = relationship("Resume", back_populates="versions")
