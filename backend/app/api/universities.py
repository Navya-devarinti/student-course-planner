from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl

from app.database import get_db
from app.dependencies import get_current_user
from app.models.university import University
from app.models.user import User

router = APIRouter(
    prefix="/universities",
    tags=["Universities"]
)


class UniversityCreate(BaseModel):
    name: str
    location: str
    website: HttpUrl | None = None


@router.post("/", status_code=status.HTTP_201_CREATED)
def register_university(
    university_data: UniversityCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only university coordinators can register a university."
        )

    existing_university = db.query(University).filter(
        University.name == university_data.name
    ).first()

    if existing_university:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A university with this name already exists."
        )

    coordinator = db.query(User).filter(
        User.id == current_user["user_id"]
    ).first()

    if not coordinator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coordinator account not found."
        )

    university = University(
        name=university_data.name,
        location=university_data.location,
        website=str(university_data.website)
        if university_data.website else None,
        approval_status="pending",
        submitted_by=current_user["user_id"]
    )

    university.coordinators.append(coordinator)

    db.add(university)
    db.commit()
    db.refresh(university)

    return {
        "message": "University registration submitted successfully.",
        "university": {
            "id": university.id,
            "name": university.name,
            "location": university.location,
            "website": university.website,
            "approval_status": university.approval_status
        }
    }


@router.get("/")
def get_universities(
    db: Session = Depends(get_db)
):
    universities = db.query(University).filter(
        University.approval_status == "approved"
    ).all()

    return [
        {
            "id": university.id,
            "name": university.name,
            "location": university.location,
            "website": university.website,
        }
        for university in universities
    ]

