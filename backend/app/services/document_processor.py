import csv
import re
from pathlib import Path

from pypdf import PdfReader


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
                    "category": row.get("category", "Core").strip() or "Core",
                }
            )

    return records


def process_pdf(file_path: str) -> str:
    """
    Extract text from all pages of a PDF document.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    reader = PdfReader(str(path))

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text.strip())

    extracted_text = "\n\n".join(pages).strip()

    if not extracted_text:
        raise ValueError("No extractable text was found in the PDF.")

    return extracted_text


def process_pdf_courses(file_path: str) -> list[dict]:
    """
    Extract course records from a text-based PDF.

    Expected examples:

        CS 501 - Advanced Computer Science - 3 credits
        CS 502 - Machine Learning - 3 credits

    Returns records in the same format used by process_csv().
    """
    extracted_text = process_pdf(file_path)

    records = []

    pattern = re.compile(
        r"^\s*"
        r"(?P<course_code>[A-Za-z]{2,5}\s*\d{3,4})"
        r"\s*[-–—:]\s*"
        r"(?P<course_name>.+?)"
        r"\s*[-–—:]\s*"
        r"(?P<credits>\d+)"
        r"\s*credits?\s*$",
        re.IGNORECASE,
    )

    for line in extracted_text.splitlines():
        match = pattern.match(line)

        if not match:
            continue

        records.append(
            {
                "course_code": match.group("course_code").strip(),
                "course_name": match.group("course_name").strip(),
                "credits": int(match.group("credits")),
            }
        )

    if not records:
        raise ValueError(
            "No course records could be extracted from the PDF. "
            "Expected lines such as "
            "'CS 501 - Advanced Computer Science - 3 credits'."
        )

    return records
