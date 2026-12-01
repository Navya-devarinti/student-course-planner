from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.program import Program
from app.models.university import University
from app.models.user import User

router = APIRouter(prefix="/programs", tags=["Programs"])


class ProgramCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    degree_type: str = Field(min_length=2, max_length=100)
    total_credits: int = Field(gt=0)
    university_id: int


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_program(
    program_data: ProgramCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Only coordinators can create programs
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only university coordinators can create programs."
        )

    # Check that the university exists
    university = db.query(University).filter(
        University.id == program_data.university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    # University must be approved
    if university.approval_status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Programs can only be added to approved universities."
        )

    # Check that the logged-in coordinator is assigned to this university
    coordinator = db.query(User).filter(
        User.id == current_user["user_id"]
    ).first()

    if not coordinator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coordinator user not found."
        )

    if university not in coordinator.universities:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this university."
        )

    # Create the program
    program = Program(
        name=program_data.name,
        degree_type=program_data.degree_type,
        total_credits=program_data.total_credits,
        university_id=program_data.university_id
    )

    db.add(program)
    db.commit()
    db.refresh(program)

    return {
        "message": "Program created successfully.",
        "program": {
            "id": program.id,
            "name": program.name,
            "degree_type": program.degree_type,
            "total_credits": program.total_credits,
            "university_id": program.university_id
        }
    }


@router.get("/university/{university_id}")
def get_programs_by_university(
    university_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check that the university exists
    university = db.query(University).filter(
        University.id == university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    # Students can only view approved universities
    if current_user["role"] == "student":
        if university.approval_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="University is not approved."
            )

    # Coordinators can only view universities they are assigned to
    if current_user["role"] == "coordinator":
        coordinator = db.query(User).filter(
            User.id == current_user["user_id"]
        ).first()

        if not coordinator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Coordinator user not found."
            )

        if university not in coordinator.universities:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not assigned to this university."
            )

    programs = db.query(Program).filter(
        Program.university_id == university_id
    ).all()

    return [
        {
            "id": program.id,
            "name": program.name,
            "degree_type": program.degree_type,
            "total_credits": program.total_credits,
            "university_id": program.university_id
        }
        for program in programs
    ]


@router.get("/{program_id}")
def get_program(
    program_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    program = db.query(Program).filter(
        Program.id == program_id
    ).first()

    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Program not found."
        )

    university = db.query(University).filter(
        University.id == program.university_id
    ).first()

    # Students can only view programs from approved universities
    if current_user["role"] == "student":
        if not university or university.approval_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="University is not approved."
            )

    # Coordinators can only view programs from their assigned universities
    if current_user["role"] == "coordinator":
        coordinator = db.query(User).filter(
            User.id == current_user["user_id"]
        ).first()

        if not coordinator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Coordinator user not found."
            )

        if not university or university not in coordinator.universities:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not assigned to this university."
            )

    return {
        "id": program.id,
        "name": program.name,
        "degree_type": program.degree_type,
        "total_credits": program.total_credits,
        "university_id": program.university_id
    }
