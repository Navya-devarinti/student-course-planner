from app.planner.balanced_workload import BalancedWorkloadStrategy


def test_balanced_workload_strategy():
    courses = [
        {"code": "CS 501", "credits": 3},
        {"code": "CS 502", "credits": 3},
        {"code": "CS 503", "credits": 3},
        {"code": "CS 504", "credits": 3},
    ]

    strategy = BalancedWorkloadStrategy()

    plan = strategy.generate_plan(
        courses=courses,
        max_credits_per_semester=6,
    )

    print("Generated balanced plan:")

    for semester_number, courses_in_semester in enumerate(plan, start=1):
        total_credits = sum(
            course["credits"] for course in courses_in_semester
        )

        print(f"Semester {semester_number}: {total_credits} credits")

        for course in courses_in_semester:
            print(f"  - {course['code']} ({course['credits']} credits)")

    assert len(plan) == 2
    assert all(
        sum(course["credits"] for course in semester) <= 6
        for semester in plan
    )
    assert sum(len(semester) for semester in plan) == 4


if __name__ == "__main__":
    test_balanced_workload_strategy()
