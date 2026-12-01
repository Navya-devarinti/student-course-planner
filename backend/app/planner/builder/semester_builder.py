class SemesterBuilder:
    """
    Builder for constructing a single planned semester.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        self._semester = {
            "semester": None,
            "term": None,
            "academic_year": None,
            "courses": [],
            "total_credits": 0,
        }

    def set_semester_number(self, semester_number: int):
        self._semester["semester"] = semester_number
        return self

    def set_term(self, term: str):
        self._semester["term"] = term
        return self

    def set_academic_year(self, academic_year: int):
        self._semester["academic_year"] = academic_year
        return self

    def add_course(self, course: dict):
        self._semester["courses"].append(course)
        self._semester["total_credits"] += course["credits"]
        return self

    def build(self):
        semester = self._semester.copy()
        semester["courses"] = list(self._semester["courses"])

        self.reset()

        return semester
