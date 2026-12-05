from app.models.student_profile import StudentProfile
from app.models.completed_course import CompletedCourse
from app.models.in_progress_course import InProgressCourse
from app.models.course import Course
from app.models.program import Program
from app.models.requirement import RequirementNode

from app.planner.fastest_graduation import (
    FastestGraduationStrategy,
)
from app.planner.balanced_workload import (
    BalancedWorkloadStrategy,
)
from app.planner.builder.plan_builder import PlanBuilder
from app.planner.validation.chain import ValidationChain
from app.planner.validation.database_validation import (
    DatabaseValidationService,
)


class DatabasePlannerService:
    """
    Generates study plans using student data, university rules,
    course prerequisites, course offerings, and planning strategies.
    """

    def __init__(self, db):
        self.db = db

    def get_student_profile(self, user_id: int):
        return (
            self.db.query(StudentProfile)
            .filter(StudentProfile.user_id == user_id)
            .first()
        )

    def get_remaining_courses(
        self,
        student_profile,
    ):
        completed_rows = (
            self.db.query(CompletedCourse)
            .filter(
                CompletedCourse.student_profile_id
                == student_profile.id
            )
            .all()
        )

        in_progress_rows = (
            self.db.query(InProgressCourse)
            .filter(
                InProgressCourse.student_profile_id
                == student_profile.id
            )
            .all()
        )

        completed_course_ids = {
            row.course_id
            for row in completed_rows
        }

        in_progress_course_ids = {
            row.course_id
            for row in in_progress_rows
        }

        excluded_course_ids = (
            completed_course_ids
            | in_progress_course_ids
        )

        requirement_course_ids = {
            row.course_id
            for row in (
                self.db.query(RequirementNode.course_id)
                .filter(
                    RequirementNode.program_id
                    == student_profile.program_id,
                    RequirementNode.course_id.isnot(None),
                )
                .all()
            )
        }

        if not requirement_course_ids:
            raise ValueError(
                "No course requirements have been configured "
                "for this program. Ask the coordinator to upload "
                "the degree requirements."
            )

        courses = (
            self.db.query(Course)
            .join(Program.courses)
            .filter(
                Program.id == student_profile.program_id,
                Course.university_id
                == student_profile.university_id,
                Course.id.in_(requirement_course_ids),
            )
            .all()
        )
        return [
            course
            for course in courses
            if course.id not in excluded_course_ids
        ]
    def get_available_courses(
        self,
        remaining_courses,
        completed_course_ids,
        context,
    ):
        available_courses = []

        prerequisites = context.get(
            "prerequisites",
            {},
        )

        for course in remaining_courses:
            course_prerequisites = prerequisites.get(
                course.id,
                [],
            )

            prerequisites_satisfied = True

            for prerequisite in course_prerequisites:
                prerequisite_course_id = (
                    prerequisite["course_id"]
                )

                minimum_grade = prerequisite.get(
                    "minimum_grade"
                )

                completed_grade = (
                    context.get(
                        "completed_courses",
                        {},
                    ).get(
                        prerequisite_course_id
                    )
                )

                if (
                    prerequisite_course_id
                    not in completed_course_ids
                ):
                    prerequisites_satisfied = False
                    break

                if (
                    minimum_grade
                    and completed_grade
                    and not self.grade_meets_requirement(
                        completed_grade,
                        minimum_grade,
                    )
                ):
                    prerequisites_satisfied = False
                    break

            if prerequisites_satisfied:
                available_courses.append(course)

        return available_courses

    @staticmethod
    def grade_meets_requirement(
        actual_grade: str,
        minimum_grade: str,
    ) -> bool:
        grade_order = {
            "A+": 4.0,
            "A": 4.0,
            "A-": 3.7,
            "B+": 3.3,
            "B": 3.0,
            "B-": 2.7,
            "C+": 2.3,
            "C": 2.0,
            "C-": 1.7,
            "D+": 1.3,
            "D": 1.0,
            "F": 0.0,
        }

        actual = grade_order.get(
            actual_grade.upper()
        )

        minimum = grade_order.get(
            minimum_grade.upper()
        )

        if actual is None or minimum is None:
            return False

        return actual >= minimum

    @staticmethod
    def get_next_term_year(
        term: str,
        academic_year: int,
    ):
        if term == "Spring":
            return "Summer", academic_year

        if term == "Summer":
            return "Fall", academic_year

        return "Spring", academic_year + 1

    def generate_plan(
        self,
        user_id: int,
        strategy_name: str,
        start_term: str,
        start_year: int,
        max_credits_per_semester: int | None = None,
    ):
        student_profile = self.get_student_profile(
            user_id
        )

        if not student_profile:
            raise ValueError(
                "Student profile not found."
            )

        validation_service = (
            DatabaseValidationService(
                self.db
            )
        )

        base_context = (
            validation_service.build_context(
                user_id
            )
        )

        effective_max_credits_per_semester = (
            max_credits_per_semester
            or base_context.get(
                "max_credits_per_semester"
            )
            or 9
        )

        if strategy_name == "fastest":
            strategy = (
                FastestGraduationStrategy()
            )

        elif strategy_name == "balanced":
            strategy = (
                BalancedWorkloadStrategy()
            )

        else:
            raise ValueError(
                "Unknown planning strategy."
            )

        chain = ValidationChain()

        remaining_courses = (
            self.get_remaining_courses(
                student_profile
            )
        )

        builder = (
            PlanBuilder()
            .set_strategy(
                strategy_name
            )
            .set_start_term(
                start_term
            )
            .set_start_year(
                start_year
            )
        )

        if not remaining_courses:
            return builder.build()

        completed_course_ids = set(
            base_context.get(
                "completed_courses",
                {},
            ).keys()
        )

        in_progress_rows = (
            self.db.query(
                InProgressCourse
            )
            .filter(
                InProgressCourse.student_profile_id
                == student_profile.id
            )
            .all()
        )

        in_progress_by_course_id = {
            row.course_id: row
            for row in in_progress_rows
        }

        def semester_position(
            term: str,
            year: int,
        ):
            term_order = {
                "Spring": 0,
                "Summer": 1,
                "Fall": 2,
            }

            return (
                year,
                term_order.get(
                    term,
                    0,
                ),
            )

        def in_progress_courses_completed_by(
            term: str,
            year: int,
        ):
            completed_by_this_semester = set()

            current_position = (
                semester_position(
                    term,
                    year,
                )
            )

            for (
                course_id,
                row,
            ) in in_progress_by_course_id.items():

                course_position = (
                    semester_position(
                        row.semester,
                        row.academic_year,
                    )
                )

                if (
                    course_position
                    < current_position
                ):
                    completed_by_this_semester.add(
                        course_id
                    )

            return (
                completed_by_this_semester
            )

        current_term = start_term
        current_year = start_year

        max_iterations = (
            len(remaining_courses)
            * 4
            + 12
        )

        iterations = 0

        while (
            remaining_courses
            and iterations
            < max_iterations
        ):
            iterations += 1

            semester_completed_course_ids = (
                completed_course_ids
                | in_progress_courses_completed_by(
                    current_term,
                    current_year,
                )
            )

            available_courses = (
                self.get_available_courses(
                    remaining_courses=remaining_courses,
                    completed_course_ids=(
                        semester_completed_course_ids
                    ),
                    context=base_context,
                )
            )

            if not available_courses:
                current_term, current_year = (
                    self.get_next_term_year(
                        current_term,
                        current_year,
                    )
                )
                continue

            semester_completed_courses = dict(
                base_context.get(
                    "completed_courses",
                    {},
                )
            )
            semester_context = {
                **base_context,
                "completed_courses": (
                    semester_completed_courses
                ),
		"in_progress_courses": (
                    semester_completed_course_ids
                    - set(
                        base_context.get(
                            "completed_courses",
                            {},
                        ).keys()
                    )
                ),
                "max_credits_per_semester": (
                    effective_max_credits_per_semester
                ),
                "current_semester_credits": 0,
                "term": current_term,
                "academic_year": current_year,
            }

            offered_courses = []

            for course in available_courses:
                offered = (
                    validation_service.is_course_offered(
                        course.id,
                        current_term,
                        current_year,
                        base_context,
                    )
                )

                if offered:
                    offered_courses.append(
                        {
                            "id": course.id,
                            "code": course.code,
                            "name": course.name,
                            "credits": course.credits,
                        }
                    )

            if not offered_courses:
                current_term, current_year = (
                    self.get_next_term_year(
                        current_term,
                        current_year,
                    )
                )
                continue

            selected_semesters = (
                strategy.generate_plan(
                    offered_courses,
                    effective_max_credits_per_semester,
                )
            )

            if not selected_semesters:
                current_term, current_year = (
                    self.get_next_term_year(
                        current_term,
                        current_year,
                    )
                )
                continue

            selected_courses = (
                selected_semesters[0]
            )

            valid_courses = []

            for course in selected_courses:
                is_valid, reason = (
                    chain.validate(
                        course,
                        semester_context,
                    )
                )

                if is_valid:
                    valid_courses.append(
                        course
                    )

            if not valid_courses:
                current_term, current_year = (
                    self.get_next_term_year(
                        current_term,
                        current_year,
                    )
                )
                continue

            builder.add_semester_from_builder(
                semester_number=(
                    len(
                        builder._plan[
                            "semesters"
                        ]
                    )
                    + 1
                ),
                term=current_term,
                academic_year=current_year,
                courses=valid_courses,
            )

            valid_course_ids = {
                course["id"]
                for course in valid_courses
            }

            remaining_courses = [
                course
                for course in remaining_courses
                if course.id
                not in valid_course_ids
            ]

            completed_course_ids.update(
                valid_course_ids
            )

            current_term, current_year = (
                self.get_next_term_year(
                    current_term,
                    current_year,
                )
            )

        if remaining_courses:
            remaining_codes = [
                course.code
                for course in remaining_courses
            ]

            raise ValueError(
                "Unable to generate a valid study plan. "
                "No remaining courses are offered in a "
                "future semester: "
                + ", ".join(
                    remaining_codes
                )
            )

        return builder.build()
