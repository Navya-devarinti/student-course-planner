from app.planner.validation.handler import ValidationHandler


class CorequisiteHandler(ValidationHandler):

    def validate(self, course, context):
        corequisites = context.get("corequisites", {}).get(
            course["id"],
            []
        )

        completed_courses = context.get("completed_courses", {})
        in_progress_courses = context.get("in_progress_courses", set())

        for corequisite in corequisites:
            required_course_id = corequisite["course_id"]
            required_code = corequisite["code"]

            is_completed = required_course_id in completed_courses
            is_in_progress = required_course_id in in_progress_courses

            if not is_completed and not is_in_progress:
                return (
                    False,
                    f"{course['code']} requires "
                    f"{required_code} to be completed or taken "
                    f"in the same term."
                )

        return self.continue_validation(course, context)
