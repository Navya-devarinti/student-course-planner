from app.planner.strategy import PlanGenerationStrategy


class BalancedWorkloadStrategy(PlanGenerationStrategy):
    def generate_plan(self, courses, max_credits_per_semester):
        if not courses:
            return []

        # Balanced workload targets 6 credits per semester,
        # but never exceeds the maximum allowed credit limit.
        target_credits = min(6, max_credits_per_semester)

        total_credits = sum(
            course["credits"] for course in courses
        )

        number_of_semesters = (
            total_credits + target_credits - 1
        ) // target_credits

        semesters = [[] for _ in range(number_of_semesters)]
        semester_credits = [0] * number_of_semesters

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
                <= target_credits
            ]

            if not available_semesters:
                raise ValueError(
                    f"Course {course['code']} cannot fit within "
                    f"the balanced semester credit target."
                )

            selected_semester = min(
                available_semesters,
                key=lambda index: semester_credits[index],
            )

            semesters[selected_semester].append(course)
            semester_credits[selected_semester] += course["credits"]

        return semesters
