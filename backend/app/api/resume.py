
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.candidate import CandidateProfile
from app.models.resume import Resume
from app.schemas.resume import ResumeResponse


router = APIRouter(prefix="/api/resumes", tags=["Resumes"])

STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "resumes"
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload", response_model=ResumeResponse, status_code=201)
async def upload_resume(
    candidate_id: int = Form(...),
    file: UploadFile = File(...),
    is_master: bool = Form(False),
    db: Session = Depends(get_db)
):
    candidate = db.query(CandidateProfile).filter(
        CandidateProfile.id == candidate_id
    ).first()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    original_filename = file.filename or "resume"
    extension = Path(original_filename).suffix.lower()

    if extension not in [".pdf", ".docx"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    file_content = await file.read()

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 10 MB.")

    if extension == ".pdf" and not file_content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF file.")

    if extension == ".docx" and not file_content.startswith(b"PK"):
        raise HTTPException(status_code=400, detail="Invalid DOCX file.")

    if is_master:
        db.query(Resume).filter(
            Resume.candidate_profile_id == candidate_id
        ).update(
            {"is_master": False},
            synchronize_session=False
        )

    stored_filename = f"{uuid.uuid4()}{extension}"
    stored_path = STORAGE_DIR / stored_filename

    try:
        stored_path.write_bytes(file_content)

        resume = Resume(
            candidate_profile_id=candidate_id,
            title=Path(original_filename).stem,
            original_filename=original_filename,
            stored_path=str(stored_path),
            file_type=extension.lstrip("."),
            is_master=is_master
        )

        db.add(resume)
        db.commit()
        db.refresh(resume)

        return resume

    except Exception:
        db.rollback()

        if stored_path.exists():
            stored_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save resume."
        )


@router.get("/candidate/{candidate_id}", response_model=list[ResumeResponse])
def get_candidate_resumes(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    candidate = db.query(CandidateProfile).filter(
        CandidateProfile.id == candidate_id
    ).first()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")

    return db.query(Resume).filter(
        Resume.candidate_profile_id == candidate_id
    ).order_by(Resume.created_at.desc()).all()


@router.get("/candidate/{candidate_id}/master", response_model=ResumeResponse)
def get_master_resume(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(
        Resume.candidate_profile_id == candidate_id,
        Resume.is_master.is_(True)
    ).first()

    if not resume:
        raise HTTPException(status_code=404, detail="Master resume not found.")

    return resume


@router.put("/{resume_id}/set-master", response_model=ResumeResponse)
def set_master_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    db.query(Resume).filter(
        Resume.candidate_profile_id == resume.candidate_profile_id
    ).update(
        {"is_master": False},
        synchronize_session=False
    )

    resume.is_master = True

    db.commit()
    db.refresh(resume)

    return resume
