from fastapi import APIRouter, Depends, HTTPException
from app.requirements.progress import calculate_degree_progress
from app.models.student_profile import StudentProfile
from app.dependencies import get_current_user
from app.database import get_db
from app.planner.database_planner import DatabasePlannerService
from app.models.study_plan import StudyPlan
from app.models.planned_semester import PlannedSemester
from app.models.planned_course import PlannedCourse
from app.schemas.planner import (
    SavedStudyPlanResponse,
    SavedStudyPlanListResponse,
)
from app.schemas.planner import (
    GeneratePlanRequest,
    GeneratePlanResponse,
    PlannedCourseResponse,
    PlannedSemesterResponse,
)


router = APIRouter(
    prefix="/planner",
    tags=["Planner"],
)


@router.post(
    "/generate",
    response_model=GeneratePlanResponse,
)
def generate_plan(
    request: GeneratePlanRequest,
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        planner = DatabasePlannerService(db)

        plan = planner.generate_plan(
            user_id=int(current_user["user_id"]),
            strategy_name=request.strategy,
            max_credits_per_semester=(
                request.max_credits_per_semester
            ),
            start_term=request.start_term,
            start_year=request.start_year,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    # DatabasePlannerService returns the complete PlanBuilder
    # result. The actual semester list is stored under "semesters".
    semesters = []

    for semester in plan.get("semesters", []):
        semesters.append(
            PlannedSemesterResponse(
                semester=semester["semester"],
                term=semester["term"],
                academic_year=semester["academic_year"],
                courses=[
                    PlannedCourseResponse(
                        code=course["code"],
                        credits=course["credits"],
                    )
                    for course in semester.get("courses", [])
                ],
                total_credits=semester["total_credits"],
            )
        )

    student_profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id
            == int(current_user["user_id"])
         )
         .first()
    )

    degree_progress = None

    if student_profile:
        degree_progress = calculate_degree_progress(
            db=db,
            student_profile_id=student_profile.id,
            program_id=student_profile.program_id,
        )

    try:
        study_plan = StudyPlan(
            student_profile_id=student_profile.id,
            strategy_name=plan.get("strategy", request.strategy),
            status="draft",
        )

        db.add(study_plan)
        db.flush()

        for semester in plan.get("semesters", []):
            saved_semester = PlannedSemester(
                study_plan_id=study_plan.id,
                semester_name=semester["term"],
                academic_year=semester["academic_year"],
                semester_order=semester["semester"],
                total_credits=semester["total_credits"],
            )

            db.add(saved_semester)
            db.flush()

            for course in semester.get("courses", []):
                saved_course = PlannedCourse(
                    planned_semester_id=saved_semester.id,
                    course_id=course["id"],
                )
                db.add(saved_course)

        db.commit()
        db.refresh(study_plan)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the generated study plan.",
        )
    return GeneratePlanResponse(
        plan_id=study_plan.id,
        strategy=plan.get(
            "strategy",
            request.strategy,
        ),
        start_term=plan.get(
            "start_term",
            request.start_term,
        ),
        start_year=plan.get(
            "start_year",
            request.start_year,
        ),
        semesters=semesters,
        degree_progress=degree_progress,
    )
@router.get(
    "/saved",
    response_model=SavedStudyPlanListResponse,
)
def get_saved_plans(
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    student_profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id
            == int(current_user["user_id"])
        )
        .first()
    )

    if not student_profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    saved_plans = (
        db.query(StudyPlan)
        .filter(
            StudyPlan.student_profile_id
            == student_profile.id
        )
        .order_by(StudyPlan.created_at.desc())
        .all()
    )

    results = []

    for saved_plan in saved_plans:
        semesters = []

        for semester in saved_plan.semesters:
            courses = []

            for planned_course in semester.planned_courses:
                courses.append(
                    PlannedCourseResponse(
                        code=planned_course.course.code,
                        credits=planned_course.course.credits,
                    )
                )

            semesters.append(
                PlannedSemesterResponse(
                    semester=semester.semester_order,
                    term=semester.semester_name,
                    academic_year=semester.academic_year,
                    courses=courses,
                    total_credits=semester.total_credits,
                )
            )

        results.append(
            SavedStudyPlanResponse(
                plan_id=saved_plan.id,
                strategy=saved_plan.strategy_name,
                status=saved_plan.status,
                semesters=semesters,
            )
        )

    return SavedStudyPlanListResponse(plans=results)
@router.get(
    "/saved/{plan_id}",
    response_model=SavedStudyPlanResponse,
)
def get_saved_plan(
    plan_id: int,
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    student_profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id
            == int(current_user["user_id"])
        )
        .first()
    )

    if not student_profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    saved_plan = (
        db.query(StudyPlan)
        .filter(
            StudyPlan.id == plan_id,
            StudyPlan.student_profile_id
            == student_profile.id,
        )
        .first()
    )

    if not saved_plan:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found.",
        )

    semesters = []

    for semester in saved_plan.semesters:
        courses = []

        for planned_course in semester.planned_courses:
            courses.append(
                PlannedCourseResponse(
                    code=planned_course.course.code,
                    credits=planned_course.course.credits,
                )
            )

        semesters.append(
            PlannedSemesterResponse(
                semester=semester.semester_order,
                term=semester.semester_name,
                academic_year=semester.academic_year,
                courses=courses,
                total_credits=semester.total_credits,
            )
        )

    return SavedStudyPlanResponse(
        plan_id=saved_plan.id,
        strategy=saved_plan.strategy_name,
        status=saved_plan.status,
        semesters=semesters,
    )
@router.delete("/saved/{plan_id}")
def delete_saved_plan(
    plan_id: int,
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    student_profile = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id
            == int(current_user["user_id"])
        )
        .first()
    )

    if not student_profile:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    saved_plan = (
        db.query(StudyPlan)
        .filter(
            StudyPlan.id == plan_id,
            StudyPlan.student_profile_id
            == student_profile.id,
        )
        .first()
    )

    if not saved_plan:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found.",
        )

    try:
        db.delete(saved_plan)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not delete the study plan.",
        )

    return {
        "message": "Study plan deleted successfully.",
        "plan_id": plan_id,
    }
