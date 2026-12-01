from pydantic import BaseModel, Field


class StudentProfileCreate(BaseModel):
    university_id: int
    program_id: int


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    university_id: int
    program_id: int
    enrollment_status: str


class CompletedCourseCreate(BaseModel):
    course_id: int
    grade: str | None = Field(default=None, max_length=10)
    semester: str | None = Field(default=None, max_length=20)
    academic_year: int | None = None


class CompletedCourseResponse(BaseModel):
    id: int
    student_profile_id: int
    course_id: int
    course_code: str
    course_name: str
    credits: int
    grade: str | None
    semester: str | None
    academic_year: int | None


class InProgressCourseCreate(BaseModel):
    course_id: int
    semester: str = Field(min_length=1, max_length=20)
    academic_year: int


class InProgressCourseResponse(BaseModel):
    id: int
    student_profile_id: int
    course_id: int
    course_code: str
    course_name: str
    credits: int
    semester: str
    academic_year: int
