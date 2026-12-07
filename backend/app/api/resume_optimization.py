
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.resume import Resume
from app.models.resume_extraction import ResumeExtraction
from app.models.parsed_resume import ParsedResume
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.models.resume_match import ResumeMatch
from app.models.resume_optimization import ResumeOptimization

from app.services.resume_optimizer import generate_optimization


router = APIRouter(
    prefix="/api/resumes",
    tags=["Resume Optimization"]
)


@router.post("/{resume_id}/optimize/{job_id}")
def optimize_resume(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    extraction = db.query(ResumeExtraction).filter(
        ResumeExtraction.resume_id == resume_id
    ).first()

    parsed_resume = db.query(ParsedResume).filter(
        ParsedResume.resume_id == resume_id
    ).first()

    job = db.query(Job).filter(
        Job.id == job_id
    ).first()

    job_analysis = db.query(JobAnalysis).filter(
        JobAnalysis.job_id == job_id
    ).first()

    resume_match = db.query(ResumeMatch).filter(
        ResumeMatch.resume_id == resume_id,
        ResumeMatch.job_id == job_id
    ).first()

    if not extraction:
        raise HTTPException(
            status_code=404,
            detail="Resume extraction not found."
        )

    if not parsed_resume:
        raise HTTPException(
            status_code=404,
            detail="Parsed resume not found."
        )

    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    if not job_analysis:
        raise HTTPException(
            status_code=404,
            detail="Job analysis not found. Analyze the job first."
        )

    if not resume_match:
        raise HTTPException(
            status_code=404,
            detail="Resume match not found. Match the resume with the job first."
        )

    try:
        optimization_data = generate_optimization(
            resume_text=extraction.extracted_text,
            parsed_data=parsed_resume.parsed_data,
            job_data=job_analysis.analysis_data,
            match_data=resume_match.match_data
        )

        existing = db.query(ResumeOptimization).filter(
            ResumeOptimization.resume_id == resume_id,
            ResumeOptimization.job_id == job_id
        ).first()

        if existing:
            existing.optimization_data = optimization_data
            existing.optimization_version += 1
        else:
            existing = ResumeOptimization(
                resume_id=resume_id,
                job_id=job_id,
                optimization_data=optimization_data,
                optimization_version=1
            )
            db.add(existing)

        db.commit()
        db.refresh(existing)

        return {
            "message": "Resume optimization generated successfully.",
            "optimization_id": existing.id,
            "resume_id": resume_id,
            "job_id": job_id,
            "optimization_version": existing.optimization_version,
            "optimization": existing.optimization_data
        }

    except RuntimeError as error:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


@router.get("/{resume_id}/optimization/{job_id}")
def get_resume_optimization(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db)
):
    optimization = db.query(ResumeOptimization).filter(
        ResumeOptimization.resume_id == resume_id,
        ResumeOptimization.job_id == job_id
    ).first()

    if not optimization:
        raise HTTPException(
            status_code=404,
            detail="Resume optimization not found."
        )

    return {
        "optimization_id": optimization.id,
        "resume_id": optimization.resume_id,
        "job_id": optimization.job_id,
        "optimization_version": optimization.optimization_version,
        "optimization": optimization.optimization_data,
        "created_at": optimization.created_at
    }
from fastapi import Body


@router.put(
    "/{resume_id}/optimization/{job_id}/suggestions/{suggestion_index}"
)
def review_optimization_suggestion(
    resume_id: int,
    job_id: int,
    suggestion_index: int,
    status: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    if status not in ["accepted", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be accepted or rejected."
        )

    optimization = db.query(ResumeOptimization).filter(
        ResumeOptimization.resume_id == resume_id,
        ResumeOptimization.job_id == job_id
    ).first()

    if not optimization:
        raise HTTPException(
            status_code=404,
            detail="Resume optimization not found."
        )

    data = dict(optimization.optimization_data)
    suggestions = list(data.get("suggestions", []))

    if suggestion_index < 0 or suggestion_index >= len(suggestions):
        raise HTTPException(
            status_code=404,
            detail="Suggestion not found."
        )

    suggestions[suggestion_index]["review_status"] = status
    data["suggestions"] = suggestions

    optimization.optimization_data = data

    db.commit()
    db.refresh(optimization)

    return {
        "message": f"Suggestion {status} successfully.",
        "suggestion_index": suggestion_index,
        "review_status": status
    }


@router.put(
    "/{resume_id}/optimization/{job_id}/review-all"
)
def review_all_optimization_suggestions(
    resume_id: int,
    job_id: int,
    status: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    if status not in ["accepted", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be accepted or rejected."
        )

    optimization = db.query(ResumeOptimization).filter(
        ResumeOptimization.resume_id == resume_id,
        ResumeOptimization.job_id == job_id
    ).first()

    if not optimization:
        raise HTTPException(
            status_code=404,
            detail="Resume optimization not found."
        )

    data = dict(optimization.optimization_data)
    suggestions = list(data.get("suggestions", []))

    for suggestion in suggestions:
        suggestion["review_status"] = status

    data["suggestions"] = suggestions
    optimization.optimization_data = data

    db.commit()
    db.refresh(optimization)

    return {
        "message": f"All suggestions {status} successfully.",
        "reviewed_count": len(suggestions),
        "review_status": status
    }
