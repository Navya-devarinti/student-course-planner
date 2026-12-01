from app.planner.builder.semester_builder import SemesterBuilder


class PlanBuilder:
    """
    Builder for constructing a complete study plan
    from multiple semesters.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        self._plan = {
            "strategy": None,
            "start_term": None,
            "start_year": None,
            "semesters": [],
        }

    def set_strategy(self, strategy: str):
        self._plan["strategy"] = strategy
        return self

    def set_start_term(self, start_term: str):
        self._plan["start_term"] = start_term
        return self

    def set_start_year(self, start_year: int):
        self._plan["start_year"] = start_year
        return self

    def add_semester(self, semester: dict):
        self._plan["semesters"].append(semester)
        return self

    def add_semester_from_builder(
        self,
        semester_number: int,
        term: str,
        academic_year: int,
        courses: list[dict],
    ):
        builder = (
            SemesterBuilder()
            .set_semester_number(semester_number)
            .set_term(term)
            .set_academic_year(academic_year)
        )

        for course in courses:
            builder.add_course(course)

        self.add_semester(builder.build())

        return self

    def build(self):
        plan = self._plan.copy()
        plan["semesters"] = list(self._plan["semesters"])

        self.reset()

        return plan
