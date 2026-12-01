from app.planner.validation.handler import ValidationHandler


class CreditLimitHandler(ValidationHandler):

    def validate(self, course, context):
        max_credits = context.get("max_credits_per_semester")
        current_credits = context.get("current_semester_credits", 0)

        if max_credits is None:
            return self.continue_validation(course, context)

        course_credits = course["credits"]

        if current_credits + course_credits > max_credits:
            return (
                False,
                f"{course['code']} would exceed the semester "
                f"credit limit of {max_credits} credits."
            )

        return self.continue_validation(course, context)
