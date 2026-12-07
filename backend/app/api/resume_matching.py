
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.parsed_resume import ParsedResume
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.models.resume_match import ResumeMatch
from app.services.resume_matcher import calculate_match

router = APIRouter(
    prefix="/api/resumes",
    tags=["Resume Matching"]
)


@router.post("/{resume_id}/match/{job_id}")
def match_resume_with_job(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db)
):
    parsed_resume = (
        db.query(ParsedResume)
        .filter(ParsedResume.resume_id == resume_id)
        .first()
    )

    if not parsed_resume:
        raise HTTPException(
            status_code=404,
            detail="Parsed resume not found. Parse the resume first."
        )

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    job_analysis = (
        db.query(JobAnalysis)
        .filter(JobAnalysis.job_id == job_id)
        .first()
    )

    if not job_analysis:
        raise HTTPException(
            status_code=404,
            detail="Job analysis not found. Analyze the job first."
        )

    resume_data = parsed_resume.parsed_data
    job_data = job_analysis.analysis_data

    match_data = calculate_match(resume_data, job_data)

    existing_match = (
        db.query(ResumeMatch)
        .filter(
            ResumeMatch.resume_id == resume_id,
            ResumeMatch.job_id == job_id
        )
        .first()
    )

    if existing_match:
        existing_match.match_data = match_data
        existing_match.matching_version = 4
    else:
        existing_match = ResumeMatch(
            resume_id=resume_id,
            job_id=job_id,
            match_data=match_data,
            matching_version=4
        )
        db.add(existing_match)

    db.commit()
    db.refresh(existing_match)

    return {
        "message": "Resume and job matching completed successfully",
        "resume_id": resume_id,
        "job_id": job_id,
        "job_title": job.job_title,
        "match": existing_match.match_data
    }


@router.get("/{resume_id}/match/{job_id}")
def get_resume_job_match(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db)
):
    saved_match = (
        db.query(ResumeMatch)
        .filter(
            ResumeMatch.resume_id == resume_id,
            ResumeMatch.job_id == job_id
        )
        .first()
    )

    if not saved_match:
        raise HTTPException(
            status_code=404,
            detail="Match not found. Run the matching process first."
        )

    return {
        "resume_id": resume_id,
        "job_id": job_id,
        "match": saved_match.match_data,
        "matching_version": saved_match.matching_version,
        "created_at": saved_match.created_at,
        "updated_at": saved_match.updated_at
    }
