from app.planner.fastest_graduation import FastestGraduationStrategy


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

print("Generated plan:")
for semester_number, courses_in_semester in enumerate(plan, start=1):
    print(f"Semester {semester_number}:")
    for course in courses_in_semester:
        print(f"  - {course['code']} ({course['credits']} credits)")
