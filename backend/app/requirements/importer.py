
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

    root.credits_required = program.total_credits

    categories = {}

    for name, order in [
        ("Core Requirements", 1),
        ("Elective Requirements", 2),
    ]:
        category = (
            db.query(RequirementNode)
            .filter(
                RequirementNode.program_id == program_id,
                RequirementNode.parent_id == root.id,
                RequirementNode.node_type == "category",
                RequirementNode.name == name,
            )
            .first()
        )

        if not category:
            category = RequirementNode(
                program_id=program_id,
                parent_id=root.id,
                name=name,
                node_type="category",
                group_rule="ALL" if name == "Core Requirements" else "CREDITS",
                credits_required=0,
                sort_order=order,
            )
            db.add(category)
            db.flush()

        category.sort_order = order
        categories[name] = category

    imported_nodes = []
    category_totals = {
        "Core Requirements": 0,
        "Elective Requirements": 0,
    }
    category_positions = {
        "Core Requirements": 0,
        "Elective Requirements": 0,
    }

    for record in records:
        course_code = record["course_code"].strip()
        course_name = record["course_name"].strip()
        credits = int(record["credits"])

        raw_category = record.get("category", "Core").strip().lower()

        if raw_category in ("elective", "electives"):
            category_name = "Elective Requirements"
        else:
            category_name = "Core Requirements"

        category = categories[category_name]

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
                name=course_name,
                credits=credits,
                university_id=university_id,
            )
            db.add(course)
            db.flush()
        else:
            course.name = course_name
            course.credits = credits

        if course not in program.courses:
            program.courses.append(course)

        node = (
            db.query(RequirementNode)
            .filter(
                RequirementNode.program_id == program_id,
                RequirementNode.course_id == course.id,
            )
            .first()
        )

        category_positions[category_name] += 1
        category_totals[category_name] += credits

        if not node:
            node = RequirementNode(
                program_id=program_id,
                parent_id=category.id,
                course_id=course.id,
                name=f"{course.code} - {course.name}",
                node_type="course",
                credits_required=credits,
                sort_order=category_positions[category_name],
            )
            db.add(node)
        else:
            node.parent_id = category.id
            node.name = f"{course.code} - {course.name}"
            node.credits_required = credits
            node.sort_order = category_positions[category_name]

        imported_nodes.append(node)

    categories["Core Requirements"].credits_required = (
        category_totals["Core Requirements"]
    )

    categories["Elective Requirements"].credits_required = max(
        0,
        program.total_credits - category_totals["Core Requirements"],
    )

    db.commit()

    return imported_nodes
