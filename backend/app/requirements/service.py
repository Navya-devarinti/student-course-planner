from sqlalchemy.orm import Session

from app.models.requirement import RequirementNode
from app.requirements.composite import (
    CourseRequirement,
    RequirementGroup,
)


def build_requirement_tree(
    db: Session,
    program_id: int,
):
    """
    Build a Composite requirement tree from
    database RequirementNode records.
    """

    nodes = (
        db.query(RequirementNode)
        .filter(RequirementNode.program_id == program_id)
        .order_by(RequirementNode.sort_order, RequirementNode.id)
        .all()
    )

    if not nodes:
        raise ValueError(
            f"No requirement nodes found for program {program_id}."
        )

    components = {}

    for node in nodes:
        if node.node_type == "course":
            if node.course is None:
                raise ValueError(
                    f"Requirement node {node.id} has no course."
                )

            component = CourseRequirement(
                name=node.name,
                credits=node.credits_required or node.course.credits,
            )

        else:
            component = RequirementGroup(
                name=node.name,
                required_credits=node.credits_required,
            )
        components[node.id] = component

    root = None

    for node in nodes:
        component = components[node.id]

        if node.parent_id is None:
            root = component
            continue

        parent = components.get(node.parent_id)

        if parent is None:
            raise ValueError(
                f"Parent requirement {node.parent_id} "
                f"was not found."
            )

        if not isinstance(parent, RequirementGroup):
            raise ValueError(
                f"Requirement node {node.parent_id} "
                f"cannot contain children."
            )

        parent.add(component)

    if root is None:
        raise ValueError(
            f"Program {program_id} has no root requirement."
        )

    return root
