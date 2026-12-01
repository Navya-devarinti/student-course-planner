from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.course import Course
from app.models.prerequisite import Prerequisite
from app.models.university import University
from app.models.user import User


router = APIRouter(
    prefix="/prerequisites",
    tags=["Prerequisites"]
)


class PrerequisiteCreate(BaseModel):
    course_id: int
    required_course_id: int
    minimum_grade: str | None = Field(
        default=None,
        max_length=10
    )


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED
)
def create_prerequisite(
    prerequisite_data: PrerequisiteCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only coordinators can create prerequisites
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only university coordinators can create prerequisites."
        )

    # Find the course
    course = db.query(Course).filter(
        Course.id == prerequisite_data.course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found."
        )

    # Find the required course
    required_course = db.query(Course).filter(
        Course.id == prerequisite_data.required_course_id
    ).first()

    if not required_course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Required course not found."
        )

    # A course cannot be its own prerequisite
    if course.id == required_course.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A course cannot be its own prerequisite."
        )

    # Both courses must belong to the same university
    if course.university_id != required_course.university_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course and prerequisite must belong to the same university."
        )

    # Find the university
    university = db.query(University).filter(
        University.id == course.university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    # University must be approved
    if university.approval_status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prerequisites can only be added to approved universities."
        )

    # Check coordinator assignment
    coordinator = db.query(User).filter(
        User.id == current_user["user_id"]
    ).first()

    if not coordinator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coordinator user not found."
        )

    if university not in coordinator.universities:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this university."
        )

    # Prevent duplicate prerequisite
    existing = db.query(Prerequisite).filter(
        Prerequisite.course_id == course.id,
        Prerequisite.required_course_id == required_course.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This prerequisite already exists."
        )

    prerequisite = Prerequisite(
        course_id=course.id,
        required_course_id=required_course.id,
        minimum_grade=prerequisite_data.minimum_grade
    )

    db.add(prerequisite)
    db.commit()
    db.refresh(prerequisite)

    return {
        "message": "Prerequisite created successfully.",
        "prerequisite": {
            "id": prerequisite.id,
            "course_id": course.id,
            "course_code": course.code,
            "course_name": course.name,
            "required_course_id": required_course.id,
            "required_course_code": required_course.code,
            "required_course_name": required_course.name,
            "minimum_grade": prerequisite.minimum_grade
        }
    }


@router.get("/course/{course_id}")
def get_prerequisites_for_course(
    course_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found."
        )

    university = db.query(University).filter(
        University.id == course.university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    # Students can only view prerequisites from approved universities
    if current_user["role"] == "student":
        if university.approval_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="University is not approved."
            )

    # Coordinators can only view their assigned university
    elif current_user["role"] == "coordinator":
        coordinator = db.query(User).filter(
            User.id == current_user["user_id"]
        ).first()

        if not coordinator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Coordinator user not found."
            )

        if university not in coordinator.universities:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not assigned to this university."
            )

    prerequisites = db.query(Prerequisite).filter(
        Prerequisite.course_id == course_id
    ).all()

    return [
        {
            "id": prerequisite.id,
            "course_id": prerequisite.course_id,
            "course_code": prerequisite.course.code,
            "course_name": prerequisite.course.name,
            "required_course_id": prerequisite.required_course_id,
            "required_course_code": prerequisite.required_course.code,
            "required_course_name": prerequisite.required_course.name,
            "minimum_grade": prerequisite.minimum_grade
        }
        for prerequisite in prerequisites
    ]
