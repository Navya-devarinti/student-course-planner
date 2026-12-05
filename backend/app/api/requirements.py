from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.models.course import Course
from app.models.program import Program
from app.models.university import University
from app.models.user import User
from app.database import get_db
from app.dependencies import get_current_user
from app.models.requirement import RequirementNode
from app.requirements.progress import calculate_degree_progress
from app.models.student_profile import StudentProfile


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
@router.get("/progress")
def get_student_degree_progress(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=403,
            detail="Only students can view their degree progress.",
        )

    student = (
        db.query(StudentProfile)
        .filter(
            StudentProfile.user_id == current_user["user_id"]
        )
        .first()
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    try:
        return calculate_degree_progress(
            db=db,
            student_profile_id=student.id,
            program_id=student.program_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )
@router.post("/program/{program_id}/categories/{category_id}/courses")
def add_course_to_requirement(
    program_id: int,
    category_id: int,
    course_id: int = Body(..., embed=True),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Only coordinators can modify degree requirements.
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=403,
            detail="Only coordinators can modify degree requirements.",
        )

    # Find the program.
    program = (
        db.query(Program)
        .filter(Program.id == program_id)
        .first()
    )

    if program is None:
        raise HTTPException(
            status_code=404,
            detail="Program not found.",
        )

    # Find the coordinator.
    coordinator = (
        db.query(User)
        .filter(User.id == current_user["user_id"])
        .first()
    )

    if coordinator is None:
        raise HTTPException(
            status_code=404,
            detail="Coordinator not found.",
        )

    # Verify coordinator access to the university.
    university = (
        db.query(University)
        .filter(University.id == program.university_id)
        .first()
    )

    if university is None or university not in coordinator.universities:
        raise HTTPException(
            status_code=403,
            detail="You are not assigned to this university.",
        )

    # Find the requirement category.
    category = (
        db.query(RequirementNode)
        .filter(
            RequirementNode.id == category_id,
            RequirementNode.program_id == program_id,
            RequirementNode.node_type == "category",
        )
        .first()
    )

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Requirement category not found.",
        )

    # Find the course.
    course = (
        db.query(Course)
        .filter(
            Course.id == course_id,
            Course.university_id == program.university_id,
        )
        .first()
    )

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found in this university.",
        )

    # Verify that the course is assigned to the program.
    if course not in program.courses:
        raise HTTPException(
            status_code=400,
            detail="Course is not assigned to this program.",
        )

    # Prevent duplicate requirement entries.
    existing = (
        db.query(RequirementNode)
        .filter(
            RequirementNode.program_id == program_id,
            RequirementNode.course_id == course_id,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This course already exists in the degree requirements.",
        )

    # Determine the next position in the category.
    next_position = max(
        (child.sort_order for child in category.children),
        default=0,
    ) + 1

    # Create the course requirement.
    requirement = RequirementNode(
        program_id=program_id,
        parent_id=category.id,
        course_id=course.id,
        name=f"{course.code} - {course.name}",
        node_type="course",
        credits_required=course.credits,
        sort_order=next_position,
    )

    db.add(requirement)
    db.commit()
    db.refresh(requirement)

    return {
        "message": "Course added to degree requirements successfully.",
        "requirement_id": requirement.id,
        "category": category.name,
        "course": {
            "id": course.id,
            "code": course.code,
            "name": course.name,
            "credits": course.credits,
        },
    }
