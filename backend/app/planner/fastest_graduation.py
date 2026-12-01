from app.planner.strategy import PlanGenerationStrategy


class FastestGraduationStrategy(PlanGenerationStrategy):
    """
    Strategy that tries to complete the available courses
    in the fewest number of semesters.
    """

    def generate_plan(self, courses, max_credits_per_semester):
        semesters = []
        current_semester = []
        current_credits = 0

        for course in courses:
            course_credits = course["credits"]

            if current_credits + course_credits <= max_credits_per_semester:
                current_semester.append(course)
                current_credits += course_credits
            else:
                semesters.append(current_semester)
                current_semester = [course]
                current_credits = course_credits

        if current_semester:
            semesters.append(current_semester)

        return semesters
