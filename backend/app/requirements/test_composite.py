from app.requirements.composite import (
    CourseRequirement,
    RequirementGroup,
)


def test_requirement_composite():
    core = RequirementGroup("Core Requirements")

    core.add(
        CourseRequirement(
            "CS 501 - Advanced Computer Science",
            3,
        )
    )

    core.add(
        CourseRequirement(
            "CS 502 - Machine Learning",
            3,
        )
    )

    assert core.get_name() == "Core Requirements"
    assert core.get_required_credits() == 6
