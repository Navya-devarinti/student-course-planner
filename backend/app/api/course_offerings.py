from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.course import Course
from app.models.course_offering import CourseOffering
from app.models.university import University

router = APIRouter(
    prefix="/course-offerings",
    tags=["Course Offerings"],
)


def require_coordinator(current_user: dict):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only coordinators can manage course offerings.",
        )


@router.post("/")
def create_course_offering(
    course_id: int,
    term: str,
    academic_year: int,
    is_available: bool = True,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    require_coordinator(current_user)

    course = (
        db.query(Course)
        .filter(Course.id == course_id)
        .first()
    )

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found.",
        )

    existing = (
        db.query(CourseOffering)
        .filter(
            CourseOffering.course_id == course_id,
            CourseOffering.term == term,
            CourseOffering.academic_year == academic_year,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course offering already exists.",
        )

    offering = CourseOffering(
        course_id=course_id,
        term=term,
        academic_year=academic_year,
        is_available=is_available,
    )

    db.add(offering)
    db.commit()
    db.refresh(offering)

    return {
        "id": offering.id,
        "course_id": offering.course_id,
        "course_code": course.code,
        "course_name": course.name,
        "term": offering.term,
        "academic_year": offering.academic_year,
        "is_available": offering.is_available,
    }


@router.get("/course/{course_id}")
def get_course_offerings(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if current_user["role"] not in ["coordinator", "student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view course offerings.",
        )

    course = (
        db.query(Course)
        .filter(Course.id == course_id)
        .first()
    )

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found.",
        )

    offerings = (
        db.query(CourseOffering)
        .filter(CourseOffering.course_id == course_id)
        .order_by(
            CourseOffering.academic_year,
            CourseOffering.term,
        )
        .all()
    )

    return [
        {
            "id": offering.id,
            "course_id": offering.course_id,
            "course_code": course.code,
            "course_name": course.name,
            "term": offering.term,
            "academic_year": offering.academic_year,
            "is_available": offering.is_available,
        }
        for offering in offerings
    ]


@router.get("/university/{university_id}")
def get_university_offerings(
    university_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if current_user["role"] not in ["coordinator", "student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view course offerings.",
        )

    university = (
        db.query(University)
        .filter(University.id == university_id)
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found.",
        )

    if (
        current_user["role"] == "student"
        and university.approval_status != "approved"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="University is not approved.",
        )

    offerings = (
        db.query(CourseOffering)
        .join(Course, Course.id == CourseOffering.course_id)
        .filter(Course.university_id == university_id)
        .order_by(
            CourseOffering.academic_year,
            CourseOffering.term,
            Course.code,
        )
        .all()
    )

    return [
        {
            "id": offering.id,
            "course_id": offering.course_id,
            "course_code": offering.course.code,
            "course_name": offering.course.name,
            "term": offering.term,
            "academic_year": offering.academic_year,
            "is_available": offering.is_available,
        }
        for offering in offerings
    ]


@router.patch("/{offering_id}")
def update_course_offering(
    offering_id: int,
    term: str | None = None,
    academic_year: int | None = None,
    is_available: bool | None = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    require_coordinator(current_user)

    offering = (
        db.query(CourseOffering)
        .filter(CourseOffering.id == offering_id)
        .first()
    )

    if not offering:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course offering not found.",
        )

    if term is not None:
        offering.term = term

    if academic_year is not None:
        offering.academic_year = academic_year

    if is_available is not None:
        offering.is_available = is_available

    db.commit()
    db.refresh(offering)

    return {
        "id": offering.id,
        "course_id": offering.course_id,
        "term": offering.term,
        "academic_year": offering.academic_year,
        "is_available": offering.is_available,
    }
