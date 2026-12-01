from app.planner.strategy import PlanGenerationStrategy


class BalancedWorkloadStrategy(PlanGenerationStrategy):
    """
    Strategy that distributes courses as evenly as possible
    across semesters.
    """

    def generate_plan(self, courses, max_credits_per_semester):
        if not courses:
            return []

        total_credits = sum(course["credits"] for course in courses)

        number_of_semesters = (
            total_credits + max_credits_per_semester - 1
        ) // max_credits_per_semester

        semesters = [[] for _ in range(number_of_semesters)]
        semester_credits = [0] * number_of_semesters

        # Put larger courses first so the workload is distributed
        # more evenly.
        sorted_courses = sorted(
            courses,
            key=lambda course: course["credits"],
            reverse=True,
        )

        for course in sorted_courses:
            available_semesters = [
                index
                for index in range(number_of_semesters)
                if semester_credits[index] + course["credits"]
                <= max_credits_per_semester
            ]

            if not available_semesters:
                raise ValueError(
                    f"Course {course['code']} cannot fit within "
                    f"the semester credit limit."
                )

            selected_semester = min(
                available_semesters,
                key=lambda index: semester_credits[index],
            )

            semesters[selected_semester].append(course)
            semester_credits[selected_semester] += course["credits"]

        return semesters
