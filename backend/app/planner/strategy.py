from abc import ABC, abstractmethod


class PlanGenerationStrategy(ABC):
    """
    Base strategy for generating a student study plan.
    """

    @abstractmethod
    def generate_plan(self, courses, max_credits_per_semester):
        """
        Generate a study plan from the available courses.

        Parameters:
            courses: List of course dictionaries.
            max_credits_per_semester: Maximum credits allowed per semester.

        Returns:
            A list of semesters containing planned courses.
        """
        pass
