from app.planner.validation.handler import ValidationHandler


class CourseOfferingHandler(ValidationHandler):

    def validate(self, course, context):
        offerings = context.get("course_offerings", {}).get(
            course["id"],
            []
        )

        requested_term = context.get("term")
        requested_year = context.get("academic_year")

        if requested_term is None or requested_year is None:
            return self.continue_validation(course, context)

        matching_offering = next(
            (
                offering
                for offering in offerings
                if offering["term"].strip().lower() == requested_term.strip().lower()
		and offering["academic_year"] == requested_year
            ),
            None,
        )

        if matching_offering is None:
            return (
                False,
                f"{course['code']} is not offered in "
                f"{requested_term} {requested_year}."
            )

        if not matching_offering["is_available"]:
            return (
                False,
                f"{course['code']} is currently unavailable in "
                f"{requested_term} {requested_year}."
            )

        return self.continue_validation(course, context)
