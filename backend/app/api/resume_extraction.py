from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.resume import Resume
from app.models.resume_extraction import ResumeExtraction
from app.schemas.resume_extraction import ResumeExtractionResponse
from app.services.resume_parser import extract_resume_text

router = APIRouter(
    prefix="/api/resumes",
    tags=["Resume Extraction"]
)


@router.post(
    "/{resume_id}/extract",
    response_model=ResumeExtractionResponse
)
def extract_resume(resume_id: int, db: Session = Depends(get_db)):

    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found."
        )

    try:
        extracted_text = extract_resume_text(
            resume.stored_path,
            resume.file_type
        )

        if not extracted_text:
            raise HTTPException(
                status_code=422,
                detail=(
                    "No selectable text found. "
                    "This may be a scanned PDF."
                )
            )

        extraction = db.query(ResumeExtraction).filter(
            ResumeExtraction.resume_id == resume_id
        ).first()

        if extraction:
            extraction.extracted_text = extracted_text
        else:
            extraction = ResumeExtraction(
                resume_id=resume_id,
                extracted_text=extracted_text
            )
            db.add(extraction)

        db.commit()
        db.refresh(extraction)

        return extraction

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to extract resume text."
        )


@router.get(
    "/{resume_id}/text",
    response_model=ResumeExtractionResponse
)
def get_extracted_resume(resume_id: int, db: Session = Depends(get_db)):

    extraction = db.query(ResumeExtraction).filter(
        ResumeExtraction.resume_id == resume_id
    ).first()

    if not extraction:
        raise HTTPException(
            status_code=404,
            detail="Resume text has not been extracted yet."
        )

    return extraction