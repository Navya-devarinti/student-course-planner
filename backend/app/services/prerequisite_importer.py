from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.prerequisite import Prerequisite
from app.services.document_processor import process_csv


def import_prerequisites_from_csv(
    db: Session,
    file_path: str,
    university_id: int,
) -> list[Prerequisite]:
    records = process_prerequisite_csv(file_path)

    imported_prerequisites = []

    for record in records:
        course = (
            db.query(Course)
            .filter(
                Course.university_id == university_id,
                Course.code == record["course_code"],
            )
            .first()
        )

        if not course:
            raise ValueError(
                f"Course '{record['course_code']}' was not found "
                f"for this university."
            )

        required_course = (
            db.query(Course)
            .filter(
                Course.university_id == university_id,
                Course.code == record["prerequisite_course_code"],
            )
            .first()
        )

        if not required_course:
            raise ValueError(
                f"Prerequisite course "
                f"'{record['prerequisite_course_code']}' was not found "
                f"for this university."
            )

        existing = (
            db.query(Prerequisite)
            .filter(
                Prerequisite.course_id == course.id,
                Prerequisite.required_course_id == required_course.id,
            )
            .first()
        )

        if existing:
            existing.minimum_grade = record["minimum_grade"]
            imported_prerequisites.append(existing)
        else:
            prerequisite = Prerequisite(
                course_id=course.id,
                required_course_id=required_course.id,
                minimum_grade=record["minimum_grade"],
            )

            db.add(prerequisite)
            db.flush()

            imported_prerequisites.append(prerequisite)

    db.commit()

    return imported_prerequisites


def process_prerequisite_csv(file_path: str) -> list[dict]:
    import csv
    from pathlib import Path

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    records = []

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "course_code",
            "prerequisite_course_code",
            "minimum_grade",
        }

        if not required_columns.issubset(
            reader.fieldnames or set()
        ):
            raise ValueError(
                "Prerequisite CSV must contain "
                "course_code, prerequisite_course_code, "
                "and minimum_grade columns."
            )

        for row in reader:
            course_code = row["course_code"].strip()
            prerequisite_course_code = (
                row["prerequisite_course_code"].strip()
            )
            minimum_grade = row["minimum_grade"].strip()

            if not course_code or not prerequisite_course_code:
                continue

            records.append(
                {
                    "course_code": course_code,
                    "prerequisite_course_code":
                        prerequisite_course_code,
                    "minimum_grade": minimum_grade or None,
                }
            )

    return records
