from app.database import SessionLocal
from app.planner.database_planner import DatabasePlannerService


def main():
    db = SessionLocal()

    try:
        planner = DatabasePlannerService(db)

        student_profile = planner.get_student_profile(7)
        remaining_courses = planner.get_remaining_courses(student_profile)

        print("\nRemaining courses:")

        for course in remaining_courses:
            print(
                f"- {course.code}: "
                f"{course.name} "
                f"({course.credits} credits)"
            )

        plan = planner.generate_plan(
            user_id=7,
            strategy_name="fastest",
            max_credits_per_semester=9,
            start_term="Fall",
            start_year=2026,
        )

        print("\nGenerated plan:")

        for semester in plan["semesters"]:
            total_credits = semester["total_credits"]

            print(
                f"Semester {semester['semester']} "
                f"({semester['term']} {semester['academic_year']}):"
            )

            for course in semester["courses"]:
                print(
                    f"  - {course['code']} "
                    f"({course['credits']} credits)"
                )

            print(f"  Total credits: {total_credits}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
