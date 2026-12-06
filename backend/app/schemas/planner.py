
from pydantic import BaseModel, Field


class GeneratePlanRequest(BaseModel):
    strategy: str = Field(
        default="fastest",
        pattern="^(fastest|balanced)$",
    )

    max_credits_per_semester: int = Field(
        default=9,
        ge=1,
    )

    start_term: str = Field(
        default="Fall",
        pattern="^(Spring|Summer|Fall)$",
    )

    start_year: int = Field(
        default=2026,
        ge=2000,
        le=2100,
    )


class PlannedCourseResponse(BaseModel):
    code: str
    credits: int


class PlannedSemesterResponse(BaseModel):
    semester: int
    term: str
    academic_year: int
    courses: list[PlannedCourseResponse]
    total_credits: int


class CategoryProgressResponse(BaseModel):
    category: str
    required_credits: int
    completed_credits: int
    in_progress_credits: int
    remaining_credits: int
    listed_course_credits: int
    missing_course_options: int


class DegreeProgressResponse(BaseModel):
    program_id: int
    program_name: str
    total_required_credits: int
    completed_credits: int
    in_progress_credits: int
    remaining_credits: int
    categories: list[CategoryProgressResponse]


class GeneratePlanResponse(BaseModel):
    plan_id: int
    strategy: str
    start_term: str
    start_year: int
    semesters: list[PlannedSemesterResponse]
    degree_progress: DegreeProgressResponse | None = None
class SavedStudyPlanResponse(BaseModel):
    plan_id: int
    strategy: str
    status: str
    semesters: list[PlannedSemesterResponse]


class SavedStudyPlanListResponse(BaseModel):
    plans: list[SavedStudyPlanResponse]
