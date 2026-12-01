import csv
from pathlib import Path


def process_csv(file_path: str) -> list[dict]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    records = []

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "course_code",
            "course_name",
            "credits",
        }

        if not required_columns.issubset(reader.fieldnames or set()):
            raise ValueError(
                "CSV must contain course_code, course_name, and credits columns."
            )

        for row in reader:
            course_code = row["course_code"].strip()
            course_name = row["course_name"].strip()
            credits = int(row["credits"])

            if not course_code or not course_name:
                continue

            records.append(
                {
                    "course_code": course_code,
                    "course_name": course_name,
                    "credits": credits,
                }
            )

    return records
