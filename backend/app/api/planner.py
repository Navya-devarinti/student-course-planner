from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user
from app.database import get_db
from app.planner.database_planner import DatabasePlannerService
from app.schemas.planner import (
    GeneratePlanRequest,
    GeneratePlanResponse,
    PlannedCourseResponse,
    PlannedSemesterResponse,
)

router = APIRouter(prefix="/planner", tags=["Planner"])


@router.post("/generate", response_model=GeneratePlanResponse)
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
            max_credits_per_semester=request.max_credits_per_semester,
            start_term=request.start_term,
            start_year=request.start_year,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    semesters = []

    for semester in plan:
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
                    for course in semester["courses"]
                ],
                total_credits=semester["total_credits"],
            )
        )

    return GeneratePlanResponse(
        strategy=request.strategy,
        start_term=request.start_term,
        start_year=request.start_year,
        semesters=semesters,
    )
