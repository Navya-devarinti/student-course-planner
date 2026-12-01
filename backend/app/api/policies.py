from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.policy import UniversityPolicy
from app.models.university import University
from app.models.program import Program


router = APIRouter(
    prefix="/policies",
    tags=["University Policies"],
)


class PolicyCreate(BaseModel):
    university_id: int
    program_id: int | None = None
    policy_name: str = Field(min_length=1, max_length=150)
    policy_value: str = Field(min_length=1, max_length=200)
    description: str | None = Field(
        default=None,
        max_length=500,
    )


class PolicyUpdate(BaseModel):
    policy_value: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )
    description: str | None = Field(
        default=None,
        max_length=500,
    )


def check_coordinator_access(
    university_id: int,
    current_user: dict,
    db: Session,
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only coordinators can manage university policies.",
        )

    university = (
        db.query(University)
        .filter(University.id == university_id)
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found.",
        )

    coordinator_id = int(current_user["user_id"])

    if university not in (
        db.query(University)
        .join(University.coordinators)
        .filter(
            University.id == university_id,
        )
        .all()
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this university.",
        )


@router.get("/university/{university_id}")
def get_university_policies(
    university_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    university = (
        db.query(University)
        .filter(University.id == university_id)
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found.",
        )

    if current_user["role"] == "coordinator":
        check_coordinator_access(
            university_id,
            current_user,
            db,
        )

    elif current_user["role"] == "student":
        if university.approval_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="University is not approved.",
            )

    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view university policies.",
        )

    policies = (
        db.query(UniversityPolicy)
        .filter(
            UniversityPolicy.university_id == university_id
        )
        .all()
    )

    return [
        {
            "id": policy.id,
            "university_id": policy.university_id,
            "program_id": policy.program_id,
            "policy_name": policy.policy_name,
            "policy_value": policy.policy_value,
            "description": policy.description,
        }
        for policy in policies
    ]


@router.post("/")
def create_policy(
    policy_data: PolicyCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    check_coordinator_access(
        policy_data.university_id,
        current_user,
        db,
    )

    if policy_data.program_id is not None:
        program = (
            db.query(Program)
            .filter(
                Program.id == policy_data.program_id,
                Program.university_id == policy_data.university_id,
            )
            .first()
        )

        if not program:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The selected program does not belong to this university.",
            )

    existing = (
        db.query(UniversityPolicy)
        .filter(
            UniversityPolicy.university_id
            == policy_data.university_id,
            UniversityPolicy.program_id
            == policy_data.program_id,
            UniversityPolicy.policy_name
            == policy_data.policy_name,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This policy already exists.",
        )

    policy = UniversityPolicy(
        university_id=policy_data.university_id,
        program_id=policy_data.program_id,
        policy_name=policy_data.policy_name,
        policy_value=policy_data.policy_value,
        description=policy_data.description,
    )

    db.add(policy)
    db.commit()
    db.refresh(policy)

    return {
        "id": policy.id,
        "university_id": policy.university_id,
        "program_id": policy.program_id,
        "policy_name": policy.policy_name,
        "policy_value": policy.policy_value,
        "description": policy.description,
        "message": "University policy created successfully.",
    }


@router.patch("/{policy_id}")
def update_policy(
    policy_id: int,
    policy_data: PolicyUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    policy = (
        db.query(UniversityPolicy)
        .filter(UniversityPolicy.id == policy_id)
        .first()
    )

    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Policy not found.",
        )

    check_coordinator_access(
        policy.university_id,
        current_user,
        db,
    )

    if policy_data.policy_value is not None:
        policy.policy_value = policy_data.policy_value

    if policy_data.description is not None:
        policy.description = policy_data.description

    db.commit()
    db.refresh(policy)

    return {
        "id": policy.id,
        "university_id": policy.university_id,
        "program_id": policy.program_id,
        "policy_name": policy.policy_name,
        "policy_value": policy.policy_value,
        "description": policy.description,
        "message": "University policy updated successfully.",
    }
