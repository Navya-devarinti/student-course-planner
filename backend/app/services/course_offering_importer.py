import csv
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.course_offering import CourseOffering


def process_course_offerings_csv(file_path: str) -> list[dict]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    records = []

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "course_code",
            "term",
            "academic_year",
            "is_available",
        }

        if not required_columns.issubset(reader.fieldnames or set()):
            raise ValueError(
                "Course offerings CSV must contain "
                "course_code, term, academic_year, and is_available columns."
            )

        for row in reader:
            course_code = row["course_code"].strip()
            term = row["term"].strip()
            academic_year = int(row["academic_year"])
            is_available_value = row["is_available"].strip().lower()

            if not course_code or not term:
                continue

            if is_available_value in {"true", "1", "yes", "y"}:
                is_available = True
            elif is_available_value in {"false", "0", "no", "n"}:
                is_available = False
            else:
                raise ValueError(
                    f"Invalid is_available value '{row['is_available']}' "
                    f"for course '{course_code}'."
                )

            records.append(
                {
                    "course_code": course_code,
                    "term": term,
                    "academic_year": academic_year,
                    "is_available": is_available,
                }
            )

    return records


def import_course_offerings_from_csv(
    db: Session,
    file_path: str,
    university_id: int,
):
    records = process_course_offerings_csv(file_path)

    imported_offerings = []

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
                f"Course '{record['course_code']}' "
                f"was not found for this university."
            )

        existing = (
            db.query(CourseOffering)
            .filter(
                CourseOffering.course_id == course.id,
                CourseOffering.term == record["term"],
                CourseOffering.academic_year == record["academic_year"],
            )
            .first()
        )

        if existing:
            existing.is_available = record["is_available"]
            imported_offerings.append(existing)
        else:
            offering = CourseOffering(
                course_id=course.id,
                term=record["term"],
                academic_year=record["academic_year"],
                is_available=record["is_available"],
            )

            db.add(offering)
            db.flush()

            imported_offerings.append(offering)

    db.commit()

    return imported_offerings
