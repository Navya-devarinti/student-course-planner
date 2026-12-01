import csv
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.policy import UniversityPolicy
from app.models.program import Program


def process_policy_csv(file_path: str) -> list[dict]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    records = []

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "policy_name",
            "policy_value",
            "description",
        }

        if not required_columns.issubset(reader.fieldnames or set()):
            raise ValueError(
                "Policy CSV must contain "
                "policy_name, policy_value, and description columns."
            )

        for row in reader:
            policy_name = row["policy_name"].strip()
            policy_value = row["policy_value"].strip()
            description = row["description"].strip()

            if not policy_name or not policy_value:
                continue

            records.append(
                {
                    "policy_name": policy_name,
                    "policy_value": policy_value,
                    "description": description or None,
                }
            )

    return records


def import_policies_from_csv(
    db: Session,
    file_path: str,
    university_id: int,
    program_id: int | None = None,
) -> list[UniversityPolicy]:

    records = process_policy_csv(file_path)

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
                "The selected program does not belong "
                "to the selected university."
            )

    imported_policies = []

    for record in records:
        existing = (
            db.query(UniversityPolicy)
            .filter(
                UniversityPolicy.university_id == university_id,
                UniversityPolicy.program_id == program_id,
                UniversityPolicy.policy_name == record["policy_name"],
            )
            .first()
        )

        if existing:
            existing.policy_value = record["policy_value"]
            existing.description = record["description"]
            imported_policies.append(existing)

        else:
            policy = UniversityPolicy(
                university_id=university_id,
                program_id=program_id,
                policy_name=record["policy_name"],
                policy_value=record["policy_value"],
                description=record["description"],
            )

            db.add(policy)
            db.flush()

            imported_policies.append(policy)

    db.commit()

    return imported_policies
