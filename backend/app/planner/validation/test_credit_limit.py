from app.planner.validation.credit_limit_handler import CreditLimitHandler


def test_credit_limit_allows_course():
    handler = CreditLimitHandler()

    course = {
        "id": 2,
        "code": "CS 502",
        "credits": 3,
    }

    context = {
        "max_credits_per_semester": 9,
        "current_semester_credits": 6,
    }

    valid, reason = handler.validate(course, context)

    print("Test 1 - Course within credit limit")
    print("Validation result:", valid)
    print("Reason:", reason)

    assert valid is True
    assert reason is None


def test_credit_limit_rejects_course():
    handler = CreditLimitHandler()

    course = {
        "id": 4,
        "code": "CS 505",
        "credits": 6,
    }

    context = {
        "max_credits_per_semester": 9,
        "current_semester_credits": 6,
    }

    valid, reason = handler.validate(course, context)

    print("\nTest 2 - Course exceeds credit limit")
    print("Validation result:", valid)
    print("Reason:", reason)

    assert valid is False
    assert "credit limit of 9 credits" in reason


if __name__ == "__main__":
    test_credit_limit_allows_course()
    test_credit_limit_rejects_course()
