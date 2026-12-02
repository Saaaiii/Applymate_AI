from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON
from app.database.database import Base


class ParsedResume(Base):
    __tablename__ = "parsed_resumes"

    id = Column(Integer, primary_key=True, index=True)

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        unique=True,
        nullable=False
    )

    parsed_data = Column(JSON, nullable=False)

    parser_version = Column(
        Integer,
        default=1,
        nullable=False
    )

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )