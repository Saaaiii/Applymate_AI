from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.resume import Resume
from app.models.parsed_resume import ParsedResume
from app.models.resume_intelligence import ResumeIntelligence
from app.services.resume_intelligence import analyze_resume


router = APIRouter(
    prefix="/api/resumes",
    tags=["Resume Intelligence"]
)


@router.post("/{resume_id}/intelligence")
def generate_resume_intelligence(
    resume_id: int,
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found."
        )

    parsed_resume = db.query(ParsedResume).filter(
        ParsedResume.resume_id == resume_id
    ).first()

    if not parsed_resume:
        raise HTTPException(
            status_code=404,
            detail="Parsed resume not found. Parse the resume first."
        )

    intelligence_data = analyze_resume(parsed_resume.parsed_data)

    existing = db.query(ResumeIntelligence).filter(
        ResumeIntelligence.resume_id == resume_id
    ).first()

    if existing:
        existing.intelligence_data = intelligence_data
        existing.analysis_version = 1
    else:
        existing = ResumeIntelligence(
            resume_id=resume_id,
            intelligence_data=intelligence_data,
            analysis_version=1
        )
        db.add(existing)

    db.commit()
    db.refresh(existing)

    return {
        "message": "Resume intelligence generated successfully.",
        "resume_id": resume_id,
        "analysis_version": existing.analysis_version,
        "intelligence": existing.intelligence_data
    }


@router.get("/{resume_id}/intelligence")
def get_resume_intelligence(
    resume_id: int,
    db: Session = Depends(get_db)
):
    intelligence = db.query(ResumeIntelligence).filter(
        ResumeIntelligence.resume_id == resume_id
    ).first()

    if not intelligence:
        raise HTTPException(
            status_code=404,
            detail="Resume intelligence not found."
        )

    return {
        "resume_id": intelligence.resume_id,
        "analysis_version": intelligence.analysis_version,
        "intelligence": intelligence.intelligence_data,
        "created_at": intelligence.created_at,
        "updated_at": intelligence.updated_at
    }
