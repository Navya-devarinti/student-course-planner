from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.course import Course
from app.models.program import Program
from app.models.university import University
from app.models.user import User


router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)


class CourseCreate(BaseModel):
    code: str = Field(min_length=2, max_length=30)
    name: str = Field(min_length=2, max_length=200)
    credits: int = Field(gt=0)
    description: str | None = None
    university_id: int


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_course(
    course_data: CourseCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only university coordinators can create courses."
        )

    university = db.query(University).filter(
        University.id == course_data.university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    if university.approval_status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Courses can only be added to approved universities."
        )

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

    existing_course = db.query(Course).filter(
        Course.university_id == course_data.university_id,
        Course.code == course_data.code
    ).first()

    if existing_course:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A course with this code already exists at this university."
        )

    course = Course(
        code=course_data.code,
        name=course_data.name,
        credits=course_data.credits,
        description=course_data.description,
        university_id=course_data.university_id
    )

    db.add(course)
    db.commit()
    db.refresh(course)

    return {
        "message": "Course created successfully.",
        "course": {
            "id": course.id,
            "code": course.code,
            "name": course.name,
            "credits": course.credits,
            "description": course.description,
            "university_id": course.university_id
        }
    }


@router.get("/university/{university_id}")
def get_courses_by_university(
    university_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    university = db.query(University).filter(
        University.id == university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    if current_user["role"] == "student":
        if university.approval_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="University is not approved."
            )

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

    courses = db.query(Course).filter(
        Course.university_id == university_id
    ).all()

    return [
        {
            "id": course.id,
            "code": course.code,
            "name": course.name,
            "credits": course.credits,
            "description": course.description,
            "university_id": course.university_id
        }
        for course in courses
    ]


@router.post("/{course_id}/programs/{program_id}")
def add_course_to_program(
    course_id: int,
    program_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only university coordinators can assign courses to programs."
        )

    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found."
        )

    program = db.query(Program).filter(
        Program.id == program_id
    ).first()

    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Program not found."
        )

    if course.university_id != program.university_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course and program must belong to the same university."
        )

    coordinator = db.query(User).filter(
        User.id == current_user["user_id"]
    ).first()

    if not coordinator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coordinator user not found."
        )

    university = db.query(University).filter(
        University.id == course.university_id
    ).first()

    if not university or university not in coordinator.universities:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this university."
        )

    if course not in program.courses:
        program.courses.append(course)
        db.commit()

    return {
        "message": "Course added to program successfully.",
        "course_id": course.id,
        "program_id": program.id
    }


@router.get("/program/{program_id}")
def get_courses_by_program(
    program_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    program = db.query(Program).filter(
        Program.id == program_id
    ).first()

    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Program not found."
        )

    university = db.query(University).filter(
        University.id == program.university_id
    ).first()

    if current_user["role"] == "student":
        if not university or university.approval_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="University is not approved."
            )

    elif current_user["role"] == "coordinator":
        coordinator = db.query(User).filter(
            User.id == current_user["user_id"]
        ).first()

        if not coordinator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Coordinator user not found."
            )

        if not university or university not in coordinator.universities:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not assigned to this university."
            )

    return [
        {
            "id": course.id,
            "code": course.code,
            "name": course.name,
            "credits": course.credits,
            "description": course.description,
            "university_id": course.university_id
        }
        for course in program.courses
    ]
