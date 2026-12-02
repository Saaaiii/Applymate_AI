from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import relationship

from app.database.database import Base


class ResumeExtraction(Base):
    __tablename__ = "resume_extractions"

    id = Column(Integer, primary_key=True, index=True)

    resume_id = Column(
        Integer,
        ForeignKey("resumes.id"),
        unique=True,
        nullable=False
    )

    extracted_text = Column(Text, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    resume = relationship("Resume")
