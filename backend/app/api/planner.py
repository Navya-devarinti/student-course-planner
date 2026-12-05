from fastapi import APIRouter, Depends, HTTPException
from app.requirements.progress import calculate_degree_progress
from app.models.student_profile import StudentProfile
from app.dependencies import get_current_user
from app.database import get_db
from app.planner.database_planner import DatabasePlannerService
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

    return GeneratePlanResponse(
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
