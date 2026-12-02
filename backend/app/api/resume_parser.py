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


@router.post(
    "/{resume_id}/parse",
    response_model=ParsedResumeResponse
)
def parse_resume(resume_id: int, db: Session = Depends(get_db)):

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
            status_code=409,
            detail="Extract resume text before parsing."
        )

    try:
        parsed_data = structure_resume(extraction.extracted_text)

        parsed_resume = db.query(ParsedResume).filter(
            ParsedResume.resume_id == resume_id
        ).first()

        if parsed_resume:
            parsed_resume.parsed_data = parsed_data
        else:
            parsed_resume = ParsedResume(
                resume_id=resume_id,
                parsed_data=parsed_data
            )
            db.add(parsed_resume)

        db.commit()
        db.refresh(parsed_resume)

        return parsed_resume

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to structure resume information."
        )


@router.get(
    "/{resume_id}/parsed",
    response_model=ParsedResumeResponse
)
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
            detail="Resume has not been parsed yet."
        )

    return parsed_resume