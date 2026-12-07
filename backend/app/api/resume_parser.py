
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.resume import Resume
from app.models.resume_extraction import ResumeExtraction
from app.models.parsed_resume import ParsedResume
from app.schemas.parsed_resume import ParsedResumeResponse
from app.services.resume_structurer import structure_resume


router = APIRouter(
    prefix="/api/resumes",
    tags=["Resume Parsing"]
)


@router.post("/{resume_id}/parse", response_model=ParsedResumeResponse)
def parse_resume(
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

    extraction = db.query(ResumeExtraction).filter(
        ResumeExtraction.resume_id == resume_id
    ).first()

    if not extraction:
        raise HTTPException(
            status_code=404,
            detail="Extracted resume text not found. Extract the resume first."
        )

    parsed_data = structure_resume(extraction.extracted_text)

    existing_parsed = db.query(ParsedResume).filter(
        ParsedResume.resume_id == resume_id
    ).first()

    if existing_parsed:
        existing_parsed.parsed_data = parsed_data
        existing_parsed.parser_version = 2
    else:
        existing_parsed = ParsedResume(
            resume_id=resume_id,
            parsed_data=parsed_data,
            parser_version=2
        )
        db.add(existing_parsed)

    db.commit()
    db.refresh(existing_parsed)

    return existing_parsed


@router.get("/{resume_id}/parsed", response_model=ParsedResumeResponse)
def get_parsed_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):
    parsed_resume = db.query(ParsedResume).filter(
        ParsedResume.resume_id == resume_id
    ).first()

    if not parsed_resume:
        raise HTTPException(
            status_code=404,
            detail="Parsed resume not found."
        )

    return parsed_resume
