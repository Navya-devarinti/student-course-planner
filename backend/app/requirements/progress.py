from sqlalchemy.orm import Session

from app.models.requirement import RequirementNode
from app.models.completed_course import CompletedCourse
from app.models.in_progress_course import InProgressCourse
from app.models.program import Program


def calculate_degree_progress(
    db: Session,
    student_profile_id: int,
    program_id: int,
):
    program = (
        db.query(Program)
        .filter(Program.id == program_id)
        .first()
    )

    if not program:
        raise ValueError("Program not found.")

    completed_rows = (
        db.query(CompletedCourse)
        .filter(
            CompletedCourse.student_profile_id
            == student_profile_id
        )
        .all()
    )

    in_progress_rows = (
        db.query(InProgressCourse)
        .filter(
            InProgressCourse.student_profile_id
            == student_profile_id
        )
        .all()
    )

    completed_ids = {
        row.course_id for row in completed_rows
    }

    in_progress_ids = {
        row.course_id for row in in_progress_rows
    }

    categories = (
        db.query(RequirementNode)
        .filter(
            RequirementNode.program_id == program_id,
            RequirementNode.node_type == "category",
        )
        .order_by(RequirementNode.sort_order)
        .all()
    )

    category_progress = []

    for category in categories:
        course_nodes = category.children

        completed_credits = sum(
            node.course.credits
            for node in course_nodes
            if node.course
            and node.course_id in completed_ids
        )

        in_progress_credits = sum(
            node.course.credits
            for node in course_nodes
            if node.course
            and node.course_id in in_progress_ids
        )

        listed_course_credits = sum(
            node.course.credits
            for node in course_nodes
            if node.course
        )

        required = category.credits_required or 0

        remaining = max(
            0,
            required
            - completed_credits
            - in_progress_credits,
        )

        missing_options = max(
            0,
            required - listed_course_credits,
        )

        category_progress.append({
            "category": category.name,
            "required_credits": required,
            "completed_credits": completed_credits,
            "in_progress_credits": in_progress_credits,
            "remaining_credits": remaining,
            "listed_course_credits": listed_course_credits,
            "missing_course_options": missing_options,
        })

    completed_total = sum(
        item["completed_credits"]
        for item in category_progress
    )

    in_progress_total = sum(
        item["in_progress_credits"]
        for item in category_progress
    )

    return {
        "program_id": program.id,
        "program_name": program.name,
        "total_required_credits": program.total_credits,
        "completed_credits": completed_total,
        "in_progress_credits": in_progress_total,
        "remaining_credits": max(
            0,
            program.total_credits
            - completed_total
            - in_progress_total,
        ),
        "categories": category_progress,
    }
