from app.planner.service import (
    PlanGenerationService,
    get_strategy,
)


courses = [
    {"code": "CS 501", "credits": 3},
    {"code": "CS 502", "credits": 3},
    {"code": "CS 503", "credits": 3},
    {"code": "CS 504", "credits": 3},
]


print("Testing fastest strategy...")

fastest_strategy = get_strategy("fastest")
fastest_service = PlanGenerationService(fastest_strategy)

fastest_plan = fastest_service.generate_plan(
    courses=courses,
    max_credits_per_semester=6,
)

for semester_number, semester_courses in enumerate(
    fastest_plan, start=1
):
    print(f"Semester {semester_number}:")
    for course in semester_courses:
        print(f"  - {course['code']}")


print("\nTesting balanced strategy...")

balanced_strategy = get_strategy("balanced")
balanced_service = PlanGenerationService(balanced_strategy)

balanced_plan = balanced_service.generate_plan(
    courses=courses,
    max_credits_per_semester=6,
)

for semester_number, semester_courses in enumerate(
    balanced_plan, start=1
):
    print(f"Semester {semester_number}:")
    for course in semester_courses:
        print(f"  - {course['code']}")
