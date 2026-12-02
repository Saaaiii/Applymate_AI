from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, JSON, String, Text
from app.database.database import Base


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(150), nullable=True)
    email = Column(String(150), nullable=True)
    phone = Column(String(30), nullable=True)
    location = Column(String(150), nullable=True)

    professional_summary = Column(Text, nullable=True)
    skills = Column(JSON, default=list)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
