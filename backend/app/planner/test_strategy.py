from app.planner.fastest_graduation import FastestGraduationStrategy


def test_fastest_graduation_strategy():
    courses = [
        {"code": "CS 501", "credits": 3},
        {"code": "CS 502", "credits": 3},
        {"code": "CS 503", "credits": 3},
        {"code": "CS 504", "credits": 3},
    ]

    strategy = FastestGraduationStrategy()

    plan = strategy.generate_plan(
        courses=courses,
        max_credits_per_semester=6,
    )

    print("Generated fastest graduation plan:")

    for semester_number, courses_in_semester in enumerate(plan, start=1):
        total_credits = sum(
            course["credits"] for course in courses_in_semester
        )

        print(f"Semester {semester_number}: {total_credits} credits")

        for course in courses_in_semester:
            print(f"  - {course['code']} ({course['credits']} credits)")

    assert len(plan) == 2
    assert sum(course["credits"] for course in plan[0]) == 6
    assert sum(course["credits"] for course in plan[1]) == 6
    assert sum(len(semester) for semester in plan) == 4


if __name__ == "__main__":
    test_fastest_graduation_strategy()
