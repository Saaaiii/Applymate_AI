from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.candidate import CandidateProfile
from app.schemas.candidate import (
    CandidateProfileCreate,
    CandidateProfileUpdate,
    CandidateProfileResponse
)

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])


@router.post("/", response_model=CandidateProfileResponse, status_code=201)
def create_candidate(
    profile: CandidateProfileCreate,
    db: Session = Depends(get_db)
):
    candidate = CandidateProfile(**profile.model_dump())

    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    return candidate


@router.get("/{candidate_id}", response_model=CandidateProfileResponse)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(CandidateProfile).filter(
        CandidateProfile.id == candidate_id
    ).first()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    return candidate


@router.put("/{candidate_id}", response_model=CandidateProfileResponse)
def update_candidate(
    candidate_id: int,
    profile: CandidateProfileUpdate,
    db: Session = Depends(get_db)
):
    candidate = db.query(CandidateProfile).filter(
        CandidateProfile.id == candidate_id
    ).first()

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    updates = profile.model_dump(exclude_unset=True)

    for key, value in updates.items():
        setattr(candidate, key, value)

    db.commit()
    db.refresh(candidate)

    return candidate
