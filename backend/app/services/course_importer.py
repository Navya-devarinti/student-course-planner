from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.program import Program
from app.services.document_processor import process_csv


def import_courses_from_csv(
    db: Session,
    file_path: str,
    university_id: int,
    program_id: int | None = None,
) -> list[Course]:
    records = process_csv(file_path)

    if program_id:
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

    imported_courses = []

    for record in records:
        course = (
            db.query(Course)
            .filter(
                Course.university_id == university_id,
                Course.code == record["course_code"],
            )
            .first()
        )

        if course:
            course.name = record["course_name"]
            course.credits = record["credits"]
        else:
            course = Course(
                code=record["course_code"],
                name=record["course_name"],
                credits=record["credits"],
                university_id=university_id,
            )

            db.add(course)
            db.flush()

        if program_id:
            program = db.get(Program, program_id)

            if program and course not in program.courses:
                program.courses.append(course)

        imported_courses.append(course)

    db.commit()

    return imported_courses
