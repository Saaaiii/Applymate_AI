from fastapi import FastAPI

from app.database.database import Base, engine

from app.models import (
    CandidateProfile,
    Resume,
    ResumeVersion,
    ResumeExtraction,
    ParsedResume,
    Job
)

from app.api.candidate import router as candidate_router
from app.api.resume import router as resume_router
from app.api.resume_extraction import router as extraction_router
from app.api.resume_parser import router as parser_router
from app.api.job import router as job_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ApplyMate AI",
    description="AI-powered resume optimization and job matching platform",
    version="0.1.0"
)

app.include_router(candidate_router)
app.include_router(resume_router)
app.include_router(extraction_router)
app.include_router(parser_router)
app.include_router(job_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to ApplyMate AI",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected"
    }