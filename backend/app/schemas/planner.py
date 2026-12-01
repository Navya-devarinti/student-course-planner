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


class GeneratePlanResponse(BaseModel):
    strategy: str
    start_term: str
    start_year: int
    semesters: list[PlannedSemesterResponse]
