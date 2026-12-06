from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.program import Program
from app.services.document_processor import (
    process_csv,
    process_pdf_courses,
)


def import_course_records(
    db: Session,
    records: list[dict],
    university_id: int,
    program_id: int | None = None,
) -> list[Course]:
    """
    Import course records into the database.

    Records must contain:
        course_code
        course_name
        credits

    Existing courses are updated instead of duplicated.
    """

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
        course_code = record["course_code"].strip().upper()

        course = (
            db.query(Course)
            .filter(
                Course.university_id == university_id,
                Course.code == course_code,
            )
            .first()
        )

        if course:
            course.name = record["course_name"].strip()
            course.credits = record["credits"]
        else:
            course = Course(
                code=course_code,
                name=record["course_name"].strip(),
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

    return imported_courses


def import_courses_from_csv(
    db: Session,
    file_path: str,
    university_id: int,
    program_id: int | None = None,
) -> list[Course]:
    records = process_csv(file_path)

    return import_course_records(
        db=db,
        records=records,
        university_id=university_id,
        program_id=program_id,
    )


def import_courses_from_pdf(
    db: Session,
    file_path: str,
    university_id: int,
    program_id: int | None = None,
) -> list[Course]:
    records = process_pdf_courses(file_path)

    return import_course_records(
        db=db,
        records=records,
        university_id=university_id,
        program_id=program_id,
    )
