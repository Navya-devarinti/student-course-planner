from sqlalchemy.orm import Session

from app.models.student_profile import StudentProfile
from app.models.prerequisite import Prerequisite
from app.models.corequisite import Corequisite
from app.models.completed_course import CompletedCourse
from app.models.course_offering import CourseOffering
from app.models.document import AcademicDocument
from app.models.policy import UniversityPolicy
from app.models.in_progress_course import InProgressCourse


class DatabaseValidationService:
    def __init__(self, db: Session):
        self.db = db

    def build_context(self, user_id: int):
        student_profile = (
            self.db.query(StudentProfile)
            .filter(StudentProfile.user_id == user_id)
            .first()
        )

        if not student_profile:
            raise ValueError("Student profile not found.")

        prerequisites = {}

        approved_prerequisite_document = (
            self.db.query(AcademicDocument)
            .filter(
                AcademicDocument.university_id
                == student_profile.university_id,
                AcademicDocument.program_id
                == student_profile.program_id,
                AcademicDocument.document_type
                == "prerequisites",
                AcademicDocument.processing_status
                == "processed",
                AcademicDocument.approval_status
                == "approved",
            )
            .first()
        )

        if approved_prerequisite_document:
            prerequisite_rows = (
                self.db.query(Prerequisite)
                .join(Prerequisite.course)
                .filter(
                    Prerequisite.course.has(
                        university_id=student_profile.university_id
                    )
                )
                .all()
            )

            for row in prerequisite_rows:
                prerequisites.setdefault(
                    row.course_id,
                    []
                ).append(
                    {
                        "course_id": row.required_course_id,
                        "code": row.required_course.code,
                        "minimum_grade": row.minimum_grade,
                    }
                )

        corequisites = {}

        corequisite_rows = (
            self.db.query(Corequisite)
            .all()
        )

        for row in corequisite_rows:
            corequisites.setdefault(
                row.course_id,
                []
            ).append(
                {
                    "course_id": row.required_course_id,
                    "code": row.required_course.code,
                }
            )

        course_offerings = {}

        approved_course_offering_document = (
            self.db.query(AcademicDocument)
            .filter(
                AcademicDocument.university_id
                == student_profile.university_id,
                AcademicDocument.program_id
                == student_profile.program_id,
                AcademicDocument.document_type
                == "course_offerings",
                AcademicDocument.processing_status
                == "processed",
                AcademicDocument.approval_status
                == "approved",
            )
            .first()
        )

        if approved_course_offering_document:
            offering_rows = (
                self.db.query(CourseOffering)
                .join(CourseOffering.course)
                .filter(
                    CourseOffering.course.has(
                        university_id=student_profile.university_id
                    )
                )
                .all()
            )

            for row in offering_rows:
                course_offerings.setdefault(
                    row.course_id,
                    []
                ).append(
                    {
                        "term": row.term,
                        "academic_year": row.academic_year,
                        "is_available": row.is_available,
                    }
                )

        policies = {}

        approved_policy_document = (
            self.db.query(AcademicDocument)
            .filter(
                AcademicDocument.university_id
                == student_profile.university_id,
                AcademicDocument.program_id
                == student_profile.program_id,
                AcademicDocument.document_type
                == "university_policy",
                AcademicDocument.processing_status
                == "processed",
                AcademicDocument.approval_status
                == "approved",
            )
            .first()
        )

        if approved_policy_document:
            policy_rows = (
                self.db.query(UniversityPolicy)
                .filter(
                    UniversityPolicy.university_id
                    == student_profile.university_id,
                    UniversityPolicy.program_id
                    == student_profile.program_id,
                )
                .all()
            )

            for row in policy_rows:
                policies[row.policy_name] = row.policy_value

        max_credits_per_semester = None

        if "max_credits_per_semester" in policies:
            try:
                max_credits_per_semester = int(
                    policies["max_credits_per_semester"]
                )
            except ValueError:
                raise ValueError(
                    "Invalid max_credits_per_semester university policy."
                )

        completed_courses = {}

        completed_rows = (
            self.db.query(CompletedCourse)
            .filter(
                CompletedCourse.student_profile_id
                == student_profile.id
            )
            .all()
        )

        for row in completed_rows:
            if row.grade:
                completed_courses[row.course_id] = row.grade

        in_progress_rows = (
            self.db.query(InProgressCourse)
            .filter(
                InProgressCourse.student_profile_id
                == student_profile.id
            )
            .all()
        )

        in_progress_courses = {
            row.course_id
            for row in in_progress_rows
        }

        return {
            "prerequisites": prerequisites,
            "corequisites": corequisites,
            "course_offerings": course_offerings,
            "policies": policies,
            "max_credits_per_semester": max_credits_per_semester,
            "completed_courses": completed_courses,
            "in_progress_courses": in_progress_courses,
        }

    def is_course_offered(
        self,
        course_id: int,
        term: str,
        academic_year: int,
        context: dict | None = None,
    ) -> bool:
        if context is None:
            return False

        offerings = context.get(
            "course_offerings",
            {}
        ).get(
            course_id,
            []
        )

        return any(
            offering["term"].strip().lower() == term.strip().lower()
            and offering["academic_year"] == academic_year
            and offering["is_available"]
            for offering in offerings
        )
