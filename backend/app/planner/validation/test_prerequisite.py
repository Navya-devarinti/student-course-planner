from app.planner.validation.prerequisite_handler import PrerequisiteHandler


def test_prerequisite_completed():
    handler = PrerequisiteHandler()

    course = {
        "id": 2,
        "code": "CS 502",
    }

    context = {
        "prerequisites": {
            2: [
                {
                    "course_id": 1,
                    "code": "CS 501",
                    "minimum_grade": "B",
                }
            ]
        },
        "completed_courses": {
            1: "A",
        },
    }

    valid, reason = handler.validate(course, context)

    print("Test 1 - Prerequisite completed")
    print("Validation result:", valid)
    print("Reason:", reason)

    assert valid is True


def test_prerequisite_missing():
    handler = PrerequisiteHandler()

    course = {
        "id": 2,
        "code": "CS 502",
    }

    context = {
        "prerequisites": {
            2: [
                {
                    "course_id": 1,
                    "code": "CS 501",
                    "minimum_grade": "B",
                }
            ]
        },
        "completed_courses": {},
    }

    valid, reason = handler.validate(course, context)

    print("\nTest 2 - Prerequisite missing")
    print("Validation result:", valid)
    print("Reason:", reason)

    assert valid is False
    assert "CS 501" in reason
def test_prerequisite_in_progress():
    handler = PrerequisiteHandler()

    course = {
        "id": 2,
        "code": "CS 502",
    }

    context = {
        "prerequisites": {
            2: [
                {
                    "course_id": 1,
                    "code": "CS 501",
                    "minimum_grade": "B",
                }
            ]
        },
        "completed_courses": {},
        "in_progress_courses": {1},
    }

    valid, reason = handler.validate(course, context)

    assert valid is True

if __name__ == "__main__":
    test_prerequisite_completed()
    test_prerequisite_missing()
