from sqlalchemy.orm import Session

from app.models.student_profile import StudentProfile
from app.models.completed_course import CompletedCourse
from app.planner.service import get_strategy
from app.planner.builder.plan_builder import PlanBuilder
from app.planner.validation.chain import ValidationChain
from app.planner.validation.database_validation import DatabaseValidationService


class DatabasePlannerService:
    """
    Generates a study plan using courses from the student's
    actual program in the database.

    The planner is prerequisite-aware:
    courses are scheduled only after their prerequisites
    have been completed in an earlier semester.

    Course offerings are also semester-aware:
    courses are only considered for semesters in which
    the university offers them.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_student_profile(self, user_id: int):
        student_profile = (
            self.db.query(StudentProfile)
            .filter(StudentProfile.user_id == user_id)
            .first()
        )

        if not student_profile:
            raise ValueError("Student profile not found.")

        if not student_profile.program:
            raise ValueError("Student program not found.")

        return student_profile

    def get_remaining_courses(self, user_id: int):
        student_profile = self.get_student_profile(user_id)

        completed_course_ids = {
            completed.course_id
            for completed in (
                self.db.query(CompletedCourse)
                .filter(
                    CompletedCourse.student_profile_id
                    == student_profile.id
                )
                .all()
            )
        }

        remaining_courses = [
            course
            for course in student_profile.program.courses
            if course.id not in completed_course_ids
        ]

        return remaining_courses

    def get_course_prerequisite_ids(self, course_id: int, context: dict):
        prerequisites = context.get("prerequisites", {}).get(
            course_id,
            [],
        )

        return {
            prerequisite["course_id"]
            for prerequisite in prerequisites
        }

    def get_available_courses(
        self,
        remaining_courses,
        completed_course_ids,
        context,
    ):
        """
        Return courses whose prerequisites are satisfied
        by courses already completed before the current semester.
        """

        available_courses = []

        for course in remaining_courses:
            prerequisite_ids = self.get_course_prerequisite_ids(
                course.id,
                context,
            )

            if prerequisite_ids.issubset(completed_course_ids):
                available_courses.append(course)

        return available_courses

    def get_offered_courses_for_semester(
        self,
        courses,
        term,
        academic_year,
        context,
    ):
        """
        Return only courses that are offered and available
        during the requested semester.

        If no course-offering data is available for a course,
        the course is excluded when the planner is using
        approved course-offering data.
        """

        course_offerings = context.get("course_offerings", {})

        offered_courses = []

        for course in courses:
            offerings = course_offerings.get(course.id, [])

            matching_offering = next(
                (
                    offering
                    for offering in offerings
                    if offering["term"] == term
                    and offering["academic_year"] == academic_year
                    and offering["is_available"]
                ),
                None,
            )

            if matching_offering:
                offered_courses.append(course)

        return offered_courses

    def generate_plan(
        self,
        user_id: int,
        strategy_name: str,
        max_credits_per_semester: int | None = None,
        start_term: str = "Fall",
        start_year: int = 2026,
    ):
        student_profile = self.get_student_profile(user_id)

        remaining_courses = self.get_remaining_courses(user_id)

        if not remaining_courses:
            raise ValueError(
                "No remaining courses are currently eligible for planning."
            )

        validation_service = DatabaseValidationService(self.db)
        base_context = validation_service.build_context(user_id)

        # Use the approved university policy when available.
        # Fall back to the requested value for backward compatibility.
        policy_max_credits = base_context.get(
            "max_credits_per_semester"
        )

        if policy_max_credits is not None:
            effective_max_credits_per_semester = policy_max_credits
        elif max_credits_per_semester is not None:
            effective_max_credits_per_semester = (
                max_credits_per_semester
            )
        else:
            raise ValueError(
                "Maximum credits per semester is not configured."
            )

        completed_course_ids = {
            completed.course_id
            for completed in (
                self.db.query(CompletedCourse)
                .filter(
                    CompletedCourse.student_profile_id
                    == student_profile.id
                )
                .all()
            )
        }

        strategy = get_strategy(strategy_name)
        validation_chain = ValidationChain()

        plan_builder = (
            PlanBuilder()
            .set_strategy(strategy_name)
            .set_start_term(start_term)
            .set_start_year(start_year)
        )

        semester_index = 1

        while remaining_courses:
            term = self.get_term_for_semester(
                start_term,
                semester_index,
            )

            academic_year = self.get_year_for_semester(
                start_term,
                start_year,
                semester_index,
            )

            # Only courses whose prerequisites were completed
            # before this semester can be considered.
            available_courses = self.get_available_courses(
                remaining_courses=remaining_courses,
                completed_course_ids=completed_course_ids,
                context=base_context,
            )

            # Only courses actually offered in this semester
            # should be considered by the Strategy Pattern.
            semester_offered_courses = (
                self.get_offered_courses_for_semester(
                    courses=available_courses,
                    term=term,
                    academic_year=academic_year,
                    context=base_context,
                )
            )

            if not semester_offered_courses:
                semester_index += 1

                if semester_index > 100:
                    unresolved_courses = ", ".join(
                        course.code
                        for course in remaining_courses
                    )

                    raise ValueError(
                        "Unable to generate a valid study plan. "
                        "No remaining courses are offered in a "
                        "future semester: "
                        f"{unresolved_courses}"
                    )

                continue

            available_course_data = [
                {
                    "id": course.id,
                    "code": course.code,
                    "credits": course.credits,
                }
                for course in semester_offered_courses
            ]

            # Use the selected Strategy Pattern with the
            # effective university credit limit.
            semester_candidates = strategy.generate_plan(
                courses=available_course_data,
                max_credits_per_semester=(
                    effective_max_credits_per_semester
                ),
            )

            if not semester_candidates:
                raise ValueError(
                    "Unable to generate a study plan for the "
                    "available courses."
                )

            # The strategy returns one or more groups. For this
            # semester-aware planner, take the first group and
            # schedule the remaining eligible courses in later
            # semesters.
            semester_courses = semester_candidates[0]

            current_semester_credits = 0
            validated_courses = []

            semester_context = {
                **base_context,
                "max_credits_per_semester": (
                    effective_max_credits_per_semester
                ),
                "current_semester_credits": 0,
                "term": term,
                "academic_year": academic_year,
            }

            for course in semester_courses:
                is_valid, reason = validation_chain.validate(
                    course,
                    semester_context,
                )

                if not is_valid:
                    continue

                validated_courses.append(course)

                current_semester_credits += course["credits"]

                semester_context["current_semester_credits"] = (
                    current_semester_credits
                )

            if not validated_courses:
                semester_index += 1

                if semester_index > 100:
                    unresolved_courses = ", ".join(
                        course.code
                        for course in remaining_courses
                    )

                    raise ValueError(
                        "Unable to generate a valid study plan. "
                        "Validation prevented scheduling the "
                        f"remaining courses: {unresolved_courses}"
                    )

                continue

            plan_builder.add_semester_from_builder(
                semester_number=semester_index,
                term=term,
                academic_year=academic_year,
                courses=validated_courses,
            )

            # Courses scheduled in this semester become available
            # as completed prerequisites for the next semester.
            scheduled_course_ids = {
                course["id"]
                for course in validated_courses
            }

            completed_course_ids.update(scheduled_course_ids)

            # Courses planned in this semester become completed
            # for prerequisite validation in future semesters.
            for course in validated_courses:
                base_context["completed_courses"][
                    course["id"]
                ] = "A"

            remaining_courses = [
                course
                for course in remaining_courses
                if course.id not in scheduled_course_ids
            ]

            semester_index += 1

            # Safety guard against an unexpected infinite loop.
            if semester_index > 100:
                raise ValueError(
                    "Study plan generation exceeded the maximum "
                    "number of semesters."
                )

        return plan_builder.build()["semesters"]

    @staticmethod
    def get_term_for_semester(start_term: str, semester_number: int):
        terms = ["Spring", "Summer", "Fall"]

        if start_term not in terms:
            raise ValueError(
                "Invalid start term. Use Spring, Summer, or Fall."
            )

        start_index = terms.index(start_term)

        return terms[
            (start_index + semester_number - 1) % len(terms)
        ]

    @staticmethod
    def get_year_for_semester(
        start_term: str,
        start_year: int,
        semester_number: int,
    ):
        terms = ["Spring", "Summer", "Fall"]

        if start_term not in terms:
            raise ValueError(
                "Invalid start term. Use Spring, Summer, or Fall."
            )

        start_index = terms.index(start_term)
        absolute_index = start_index + semester_number - 1

        return start_year + (absolute_index // len(terms))
