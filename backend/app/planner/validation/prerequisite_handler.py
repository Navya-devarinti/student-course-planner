
from app.planner.validation.handler import ValidationHandler


class PrerequisiteHandler(ValidationHandler):

    def validate(self, course, context):
        prerequisites = context.get(
            "prerequisites", {}
        ).get(course["id"], [])

        completed_courses = context.get(
            "completed_courses", {}
        )

        in_progress_courses = context.get(
            "in_progress_courses", set()
        )

        for prerequisite in prerequisites:
            prerequisite_id = prerequisite["course_id"]
            minimum_grade = prerequisite.get("minimum_grade")

            completed_grade = completed_courses.get(
                prerequisite_id
            )

            if completed_grade is not None:
                if (
                    minimum_grade
                    and not self.grade_meets_requirement(
                        completed_grade,
                        minimum_grade,
                    )
                ):
                    return (
                        False,
                        f"{course['code']} requires at least "
                        f"a {minimum_grade} in "
                        f"{prerequisite['code']}. "
                        f"Student received {completed_grade}."
                    )

                continue

            if prerequisite_id in in_progress_courses:
                continue

            return (
                False,
                f"{course['code']} requires course "
                f"{prerequisite['code']} to be completed."
            )

        return self.continue_validation(course, context)

    @staticmethod
    def grade_meets_requirement(actual_grade, minimum_grade):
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

        actual = grade_order.get(actual_grade.upper())
        required = grade_order.get(minimum_grade.upper())

        if actual is None or required is None:
            return False

        return actual >= required

