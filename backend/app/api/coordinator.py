from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.university import University
from app.models.associations import university_coordinators

router = APIRouter(
    prefix="/coordinator",
    tags=["Coordinator"],
)


@router.get("/universities")
def get_coordinator_universities(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=403,
            detail="Only coordinators can access this endpoint.",
        )

    coordinator_id = int(current_user["user_id"])

    universities = (
        db.query(University)
        .join(
            university_coordinators,
            university_coordinators.c.university_id == University.id,
        )
        .filter(
            university_coordinators.c.user_id == coordinator_id
        )
        .all()
    )

    return [
        {
            "id": university.id,
            "name": university.name,
            "location": university.location,
            "website": university.website,
            "approval_status": university.approval_status,
        }
        for university in universities
    ]
