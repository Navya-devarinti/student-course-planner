from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.program import Program
from app.models.requirement import RequirementNode


def import_degree_requirements(
    db: Session,
    records: list[dict],
    university_id: int,
    program_id: int,
) -> list[RequirementNode]:
    """
    Create or update a requirement tree for a program
    using extracted degree-requirement course records.

    Existing courses and requirement nodes are reused.
    """

    program = (
        db.query(Program)
        .filter(
            Program.id == program_id,
            Program.university_id == university_id,
        )
        .first()
    )

    if not program:
        raise ValueError(
            "The selected program does not belong to the selected university."
        )

    # Find the existing root requirement node.
    root = (
        db.query(RequirementNode)
        .filter(
            RequirementNode.program_id == program_id,
            RequirementNode.parent_id.is_(None),
        )
        .first()
    )

    if not root:
        root = RequirementNode(
            program_id=program_id,
            name=f"{program.name} Requirements",
            node_type="degree",
            group_rule="ALL",
            credits_required=program.total_credits,
            sort_order=0,
        )

        db.add(root)
        db.flush()

    # Reuse an existing category if one already exists.
    # For the current program, this is "Core Requirements".
    category = (
        db.query(RequirementNode)
        .filter(
            RequirementNode.program_id == program_id,
            RequirementNode.parent_id == root.id,
            RequirementNode.node_type == "category",
        )
        .order_by(RequirementNode.sort_order, RequirementNode.id)
        .first()
    )

    if not category:
        category = RequirementNode(
            program_id=program_id,
            parent_id=root.id,
            name="Degree Courses",
            node_type="category",
            group_rule="ALL",
            sort_order=0,
        )

        db.add(category)
        db.flush()

    imported_nodes = []

    for index, record in enumerate(records, start=1):
        course_code = record["course_code"].strip()

        course = (
            db.query(Course)
            .filter(
                Course.university_id == university_id,
                Course.code == course_code,
            )
            .first()
        )

        if not course:
            course = Course(
                code=course_code,
                name=record["course_name"].strip(),
                credits=record["credits"],
                university_id=university_id,
            )

            db.add(course)
            db.flush()
        else:
            # Keep the course information synchronized
            # with the latest approved document.
            course.name = record["course_name"].strip()
            course.credits = record["credits"]

        # Associate the course with the program.
        if course not in program.courses:
            program.courses.append(course)

        # Reuse an existing requirement node for this course.
        node = (
            db.query(RequirementNode)
            .filter(
                RequirementNode.program_id == program_id,
                RequirementNode.parent_id == category.id,
                RequirementNode.course_id == course.id,
            )
            .first()
        )

        if not node:
            node = RequirementNode(
                program_id=program_id,
                parent_id=category.id,
                course_id=course.id,
                name=f"{course.code} - {course.name}",
                node_type="course",
                credits_required=course.credits,
                sort_order=index,
            )

            db.add(node)
        else:
            node.name = f"{course.code} - {course.name}"
            node.credits_required = course.credits
            node.sort_order = index

        imported_nodes.append(node)

    # Update the category credit total.
    category.credits_required = sum(
        record["credits"] for record in records
    )

    db.commit()

    return imported_nodes
