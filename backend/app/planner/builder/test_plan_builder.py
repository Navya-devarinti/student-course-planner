from app.planner.builder.plan_builder import PlanBuilder


def test_plan_builder():
    courses = [
        {"code": "CS 501", "credits": 3},
        {"code": "CS 502", "credits": 3},
    ]

    plan = (
        PlanBuilder()
        .set_strategy("fastest")
        .set_start_term("Fall")
        .set_start_year(2026)
        .add_semester_from_builder(
            semester_number=1,
            term="Fall",
            academic_year=2026,
            courses=courses,
        )
        .build()
    )

    print("Built study plan:")
    print(plan)

    assert plan["strategy"] == "fastest"
    assert plan["start_term"] == "Fall"
    assert plan["start_year"] == 2026
    assert len(plan["semesters"]) == 1

    semester = plan["semesters"][0]

    assert semester["semester"] == 1
    assert semester["term"] == "Fall"
    assert semester["academic_year"] == 2026
    assert len(semester["courses"]) == 2
    assert semester["total_credits"] == 6


if __name__ == "__main__":
    test_plan_builder()
