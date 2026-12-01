from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.requirement import RequirementNode


router = APIRouter(
    prefix="/requirements",
    tags=["Requirements"],
)


def build_node(node):
    return {
        "id": node.id,
        "name": node.name,
        "node_type": node.node_type,
        "group_rule": node.group_rule,
        "required_count": node.required_count,
        "credits_required": node.credits_required,
        "description": node.description,
        "course": (
            {
                "id": node.course.id,
                "code": node.course.code,
                "name": node.course.name,
                "credits": node.course.credits,
            }
            if node.course
            else None
        ),
        "children": [
            build_node(child)
            for child in node.children
        ],
    }


@router.get("/program/{program_id}")
def get_program_requirements(
    program_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in [
        "student",
        "coordinator",
        "platform_admin",
    ]:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to view requirements.",
        )

    root = (
        db.query(RequirementNode)
        .filter(
            RequirementNode.program_id == program_id,
            RequirementNode.parent_id.is_(None),
        )
        .first()
    )

    if root is None:
        raise HTTPException(
            status_code=404,
            detail="No requirement tree found for this program.",
        )

    return build_node(root)
