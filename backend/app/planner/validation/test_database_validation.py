from app.database import SessionLocal
from app.planner.validation.database_validation import (
    DatabaseValidationService,
)
from app.planner.validation.prerequisite_handler import (
    PrerequisiteHandler,
)


def main():
    db = SessionLocal()

    try:
        service = DatabaseValidationService(db)

        context = service.build_context(user_id=7)

        print("Prerequisites:")
        for course_id, prerequisites in context["prerequisites"].items():
            print(f"Course ID {course_id}: {prerequisites}")

        print("\nCompleted courses:")
        print(context["completed_courses"])

        handler = PrerequisiteHandler()

        course = {
            "id": 2,
            "code": "CS 502",
        }

        valid, reason = handler.validate(
            course,
            context,
        )

        print("\nCS 502 validation:")
        print("Validation result:", valid)
        print("Reason:", reason)

    finally:
        db.close()


if __name__ == "__main__":
    main()
