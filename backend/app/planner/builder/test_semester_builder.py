from app.planner.builder.semester_builder import SemesterBuilder


def test_semester_builder():
    course_1 = {
        "code": "CS 501",
        "credits": 3,
    }

    course_2 = {
        "code": "CS 502",
        "credits": 3,
    }

    semester = (
        SemesterBuilder()
        .set_semester_number(1)
        .set_term("Fall")
        .set_academic_year(2026)
        .add_course(course_1)
        .add_course(course_2)
        .build()
    )

    print("Built semester:")
    print(semester)

    assert semester["semester"] == 1
    assert semester["term"] == "Fall"
    assert semester["academic_year"] == 2026
    assert len(semester["courses"]) == 2
    assert semester["total_credits"] == 6


if __name__ == "__main__":
    test_semester_builder()
