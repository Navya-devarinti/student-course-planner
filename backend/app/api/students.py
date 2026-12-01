from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.student_profile import StudentProfile
from app.models.completed_course import CompletedCourse
from app.models.in_progress_course import InProgressCourse
from app.models.university import University
from app.models.program import Program
from app.models.course import Course
from app.schemas.student import (
    StudentProfileCreate,
    StudentProfileResponse,
    CompletedCourseCreate,
    CompletedCourseResponse,
    InProgressCourseCreate,
    InProgressCourseResponse,
)
router = APIRouter(
    prefix="/students",
    tags=["Students"],
)


@router.post(
    "/profile",
    response_model=StudentProfileResponse,
)
def create_student_profile(
    profile_data: StudentProfileCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can create a student profile.",
        )

    existing_profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user["user_id"])
        .first()
    )

    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student profile already exists.",
        )

    university = (
        db.query(University)
        .filter(
            University.id == profile_data.university_id,
            University.approval_status == "approved",
        )
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approved university not found.",
        )

    program = (
        db.query(Program)
        .filter(
            Program.id == profile_data.program_id,
            Program.university_id == profile_data.university_id,
        )
        .first()
    )

    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Program not found for the selected university.",
        )

    profile = StudentProfile(
        user_id=current_user["user_id"],
        university_id=profile_data.university_id,
        program_id=profile_data.program_id,
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return profile


@router.get(
    "/profile",
    response_model=StudentProfileResponse,
)
def get_student_profile(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can access a student profile.",
        )

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user["user_id"])
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found.",
        )

    return profile


@router.post(
    "/completed-courses",
    response_model=CompletedCourseResponse,
)
def add_completed_course(
    course_data: CompletedCourseCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can add completed courses.",
        )

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user["user_id"])
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found. Create your profile first.",
        )

    course = (
        db.query(Course)
        .filter(
            Course.id == course_data.course_id,
            Course.university_id == profile.university_id,
        )
        .first()
    )

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found for the student's university.",
        )

    existing_course = (
        db.query(CompletedCourse)
        .filter(
            CompletedCourse.student_profile_id == profile.id,
            CompletedCourse.course_id == course_data.course_id,
        )
        .first()
    )

    if existing_course:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is already marked as completed.",
        )

    completed_course = CompletedCourse(
        student_profile_id=profile.id,
        course_id=course_data.course_id,
        grade=course_data.grade,
        semester=course_data.semester,
        academic_year=course_data.academic_year,
    )

    db.add(completed_course)
    db.commit()
    db.refresh(completed_course)

    return {
        "id": completed_course.id,
        "student_profile_id": completed_course.student_profile_id,
        "course_id": course.id,
        "course_code": course.code,
        "course_name": course.name,
        "credits": course.credits,
        "grade": completed_course.grade,
        "semester": completed_course.semester,
        "academic_year": completed_course.academic_year,
    }


@router.get(
    "/completed-courses",
    response_model=list[CompletedCourseResponse],
)
def get_completed_courses(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can view completed courses.",
        )

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user["user_id"])
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found.",
        )

    completed_courses = (
        db.query(CompletedCourse)
        .filter(
            CompletedCourse.student_profile_id == profile.id
        )
        .all()
    )

    result = []

    for completed_course in completed_courses:
        course = (
            db.query(Course)
            .filter(Course.id == completed_course.course_id)
            .first()
        )

        if course:
            result.append(
                {
                    "id": completed_course.id,
                    "student_profile_id": completed_course.student_profile_id,
                    "course_id": course.id,
                    "course_code": course.code,
                    "course_name": course.name,
                    "credits": course.credits,
                    "grade": completed_course.grade,
                    "semester": completed_course.semester,
                    "academic_year": completed_course.academic_year,
                }
            )

    return result
@router.post(
    "/in-progress-courses",
    response_model=InProgressCourseResponse,
)
def add_in_progress_course(
    course_data: InProgressCourseCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can add in-progress courses.",
        )

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user["user_id"])
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found. Create your profile first.",
        )

    course = (
        db.query(Course)
        .filter(
            Course.id == course_data.course_id,
            Course.university_id == profile.university_id,
        )
        .first()
    )

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found for the student's university.",
        )

    completed_course = (
        db.query(CompletedCourse)
        .filter(
            CompletedCourse.student_profile_id == profile.id,
            CompletedCourse.course_id == course_data.course_id,
        )
        .first()
    )

    if completed_course:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is already marked as completed.",
        )

    existing_course = (
        db.query(InProgressCourse)
        .filter(
            InProgressCourse.student_profile_id == profile.id,
            InProgressCourse.course_id == course_data.course_id,
        )
        .first()
    )

    if existing_course:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is already marked as in-progress.",
        )

    in_progress_course = InProgressCourse(
        student_profile_id=profile.id,
        course_id=course_data.course_id,
        semester=course_data.semester,
        academic_year=course_data.academic_year,
    )

    db.add(in_progress_course)
    db.commit()
    db.refresh(in_progress_course)

    return {
        "id": in_progress_course.id,
        "student_profile_id": in_progress_course.student_profile_id,
        "course_id": course.id,
        "course_code": course.code,
        "course_name": course.name,
        "credits": course.credits,
        "semester": in_progress_course.semester,
        "academic_year": in_progress_course.academic_year,
    }
@router.get(
    "/in-progress-courses",
    response_model=list[InProgressCourseResponse],
)
def get_in_progress_courses(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can view in-progress courses.",
        )

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == current_user["user_id"])
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found.",
        )

    in_progress_courses = (
        db.query(InProgressCourse)
        .filter(
            InProgressCourse.student_profile_id == profile.id
        )
        .all()
    )

    result = []

    for in_progress_course in in_progress_courses:
        course = (
            db.query(Course)
            .filter(Course.id == in_progress_course.course_id)
            .first()
        )

        if course:
            result.append(
                {
                    "id": in_progress_course.id,
                    "student_profile_id": in_progress_course.student_profile_id,
                    "course_id": course.id,
                    "course_code": course.code,
                    "course_name": course.name,
                    "credits": course.credits,
                    "semester": in_progress_course.semester,
                    "academic_year": in_progress_course.academic_year,
                }
            )

    return result
