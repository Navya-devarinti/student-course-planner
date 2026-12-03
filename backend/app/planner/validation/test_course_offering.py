from app.planner.validation.course_offering_handler import CourseOfferingHandler


def test_course_offering_available():
    handler = CourseOfferingHandler()

    course = {
        "id": 2,
        "code": "CS 502",
        "credits": 3,
    }

    context = {
        "term": "Spring",
        "academic_year": 2027,
        "course_offerings": {
            2: [
                {
                    "term": "Spring",
                    "academic_year": 2027,
                    "is_available": True,
                }
            ]
        },
    }

    valid, reason = handler.validate(course, context)

    print("Test 1 - Course offering available")
    print("Validation result:", valid)
    print("Reason:", reason)

    assert valid is True
    assert reason is None


def test_course_offering_missing():
    handler = CourseOfferingHandler()

    course = {
        "id": 3,
        "code": "CS 503",
        "credits": 3,
    }

    context = {
        "term": "Fall",
        "academic_year": 2026,
        "course_offerings": {
            3: [
                {
                    "term": "Spring",
                    "academic_year": 2027,
                    "is_available": True,
                }
            ]
        },
    }

    valid, reason = handler.validate(course, context)

    print("\nTest 2 - Course offering missing")
    print("Validation result:", valid)
    print("Reason:", reason)

    assert valid is False
    assert "CS 503 is not offered in Fall 2026." in reason


if __name__ == "__main__":
    test_course_offering_available()
    test_course_offering_missing()
