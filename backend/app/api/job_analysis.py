
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.services.job_analyzer import analyze_job_description

router = APIRouter(prefix="/api/jobs", tags=["Job Analysis"])


@router.post("/{job_id}/analyze")
def analyze_saved_job(job_id: int, db: Session = Depends(get_db)):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    analysis_data = analyze_job_description(job.job_description)

    existing_analysis = (
        db.query(JobAnalysis)
        .filter(JobAnalysis.job_id == job_id)
        .first()
    )

    if existing_analysis:
        existing_analysis.analysis_data = analysis_data
        existing_analysis.parser_version = 2
    else:
        existing_analysis = JobAnalysis(
            job_id=job_id,
            analysis_data=analysis_data,
            parser_version=2
        )
        db.add(existing_analysis)

    db.commit()
    db.refresh(existing_analysis)

    return {
        "message": "Job description analyzed successfully",
        "job_id": job_id,
        "job_title": job.job_title,
        "analysis": existing_analysis.analysis_data
    }


@router.get("/{job_id}/analysis")
def get_job_analysis(job_id: int, db: Session = Depends(get_db)):

    analysis = (
        db.query(JobAnalysis)
        .filter(JobAnalysis.job_id == job_id)
        .first()
    )

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Job analysis not found. Analyze the job first."
        )

    return {
        "job_id": job_id,
        "analysis": analysis.analysis_data,
        "parser_version": analysis.parser_version,
        "created_at": analysis.created_at,
        "updated_at": analysis.updated_at
    }
