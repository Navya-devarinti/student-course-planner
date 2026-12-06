
from pathlib import Path
import shutil

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.associations import university_coordinators
from app.models.document import AcademicDocument
from app.models.university import University
from app.services.course_importer import import_courses_from_csv
from app.services.prerequisite_importer import import_prerequisites_from_csv
from app.services.course_offering_importer import import_course_offerings_from_csv
from app.services.policy_importer import import_policies_from_csv
from app.services.prerequisite_importer import process_prerequisite_csv
from app.services.course_offering_importer import process_course_offerings_csv
from app.services.policy_importer import process_policy_csv
from app.services.course_importer import import_courses_from_pdf
from app.requirements.importer import import_degree_requirements
from app.services.document_processor import (
    process_csv,
    process_pdf,
    process_pdf_courses,
)


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("uploads/academic_documents")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
def upload_document(
    university_id: int = Form(...),
    document_type: str = Form(...),
    program_id: int | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=403,
            detail="Only coordinators can upload academic documents.",
        )

    coordinator_id = int(current_user["user_id"])

    university = (
        db.query(University)
        .join(
            university_coordinators,
            university_coordinators.c.university_id == University.id,
        )
        .filter(
            University.id == university_id,
            university_coordinators.c.user_id == coordinator_id,
        )
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=403,
            detail="You are not assigned to this university.",
        )

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="A filename is required.",
        )

    safe_filename = Path(file.filename).name
    extension = Path(safe_filename).suffix.lower()

    supported_csv_types = {
        "degree_requirements",
        "course_catalog",
        "prerequisites",
        "course_offerings",
        "university_policy",
    }

    if extension not in {".pdf", ".csv"}:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Use PDF or CSV.",
        )

    if extension == ".csv" and document_type not in supported_csv_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported CSV document type: {document_type}",
        )

    if extension == ".pdf" and document_type not in {
        "degree_requirements",
        "course_catalog",
    }:
        raise HTTPException(
            status_code=400,
            detail="PDF uploads are currently supported only for degree requirements and course catalogs.",
        )
    university_directory = UPLOAD_DIR / str(university_id)
    university_directory.mkdir(parents=True, exist_ok=True)

    destination = university_directory / safe_filename

    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    document = AcademicDocument(
        filename=safe_filename,
        file_path=str(destination),
        file_type=extension.lstrip("."),
        document_type=document_type,
        processing_status="uploaded",
        approval_status="pending",
        university_id=university_id,
        program_id=program_id,
        uploaded_by=coordinator_id,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    try:
        if extension == ".csv":
            if document_type == "degree_requirements":
                if not program_id:
                    raise ValueError(
                        "A program must be selected for degree requirements."
                    )
                process_csv(str(destination))

            elif document_type == "course_catalog":
                process_csv(str(destination))

            elif document_type == "prerequisites":
                process_prerequisite_csv(str(destination))

            elif document_type == "course_offerings":
                process_course_offerings_csv(str(destination))

            elif document_type == "university_policy":
                process_policy_csv(str(destination))

            else:
                raise ValueError(
                    f"Unsupported CSV document type: {document_type}"
                )

            document.processing_status = "processed"

        elif extension == ".pdf":
            document.extracted_text = process_pdf(str(destination))

            if document_type in {"degree_requirements", "course_catalog"}:
                if document_type == "degree_requirements" and not program_id:
                    raise ValueError(
                        "A program must be selected for degree requirements."
                    )

                process_pdf_courses(str(destination))

            document.processing_status = "processed"
        else:
            document.processing_status = "uploaded"

        db.commit()
        db.refresh(document)

    except Exception as exc:
        db.rollback()

        document = (
            db.query(AcademicDocument)
            .filter(AcademicDocument.id == document.id)
            .first()
        )

        if document:
            document.processing_status = "failed"
            db.commit()

        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {str(exc)}",
        )

    return {
        "message": "Document uploaded successfully.",
        "document": {
            "id": document.id,
            "filename": document.filename,
            "file_type": document.file_type,
            "document_type": document.document_type,
            "processing_status": document.processing_status,
            "approval_status": document.approval_status,
            "university_id": document.university_id,
            "program_id": document.program_id,
            "uploaded_by": document.uploaded_by,
        },
    }
@router.get("/university/{university_id}")
def get_university_documents(
    university_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] != "coordinator":
        raise HTTPException(
            status_code=403,
            detail="Only coordinators can view academic documents.",
        )

    coordinator_id = int(current_user["user_id"])

    university = (
        db.query(University)
        .join(
            university_coordinators,
            university_coordinators.c.university_id == University.id,
        )
        .filter(
            University.id == university_id,
            university_coordinators.c.user_id == coordinator_id,
        )
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=403,
            detail="You are not assigned to this university.",
        )

    documents = (
        db.query(AcademicDocument)
        .filter(AcademicDocument.university_id == university_id)
        .order_by(AcademicDocument.uploaded_at.desc())
        .all()
    )

    return [
        {
            "id": document.id,
            "filename": document.filename,
            "file_type": document.file_type,
            "document_type": document.document_type,
            "processing_status": document.processing_status,
            "approval_status": document.approval_status,
            "university_id": document.university_id,
            "program_id": document.program_id,
            "uploaded_by": document.uploaded_by,
            "uploaded_at": document.uploaded_at,
        }
        for document in documents
    ]
@router.post("/{document_id}/approve")
def approve_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user["role"] not in ["coordinator", "platform_admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only coordinators or platform admins can approve documents.",
        )

    document = (
        db.query(AcademicDocument)
        .filter(AcademicDocument.id == document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    university = (
        db.query(University)
        .filter(University.id == document.university_id)
        .first()
    )

    if not university:
        raise HTTPException(
            status_code=404,
            detail="University not found.",
        )

    if current_user["role"] == "coordinator":
        coordinator_assignment = (
            db.query(university_coordinators)
            .filter(
                university_coordinators.c.university_id
                == document.university_id,
                university_coordinators.c.user_id
                == current_user["user_id"],
            )
            .first()
        )

        if not coordinator_assignment:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this university.",
            )

    if document.processing_status != "processed":
        raise HTTPException(
            status_code=400,
            detail="Only processed documents can be approved.",
        )

    if document.approval_status == "approved":
        raise HTTPException(
            status_code=400,
            detail="Document is already approved.",
        )

    try:
        file_path = document.file_path

        if document.file_type == "csv":

            if document.document_type == "degree_requirements":
                if not document.program_id:
                    raise ValueError(
                        "A program must be selected for degree requirements."
                    )

                records = process_csv(file_path)

                import_degree_requirements(
                    db=db,
                    records=records,
                    university_id=document.university_id,
                    program_id=document.program_id,
                )

            elif document.document_type == "course_catalog":
                import_courses_from_csv(
                    db=db,
                    file_path=file_path,
                    university_id=document.university_id,
                    program_id=document.program_id,
                )

            elif document.document_type == "prerequisites":
                import_prerequisites_from_csv(
                    db=db,
                    file_path=file_path,
                    university_id=document.university_id,
                )

            elif document.document_type == "course_offerings":
                import_course_offerings_from_csv(
                    db=db,
                    file_path=file_path,
                    university_id=document.university_id,
                )

            elif document.document_type == "university_policy":
                import_policies_from_csv(
                    db=db,
                    file_path=file_path,
                    university_id=document.university_id,
                    program_id=document.program_id,
                )

            else:
                raise ValueError(
                    f"Unsupported CSV document type: {document.document_type}"
                )

        elif document.file_type == "pdf":
            if document.document_type == "course_catalog":
                import_courses_from_pdf(
                    db=db,
                    file_path=file_path,
                    university_id=document.university_id,
                    program_id=document.program_id,
                )

            elif document.document_type == "degree_requirements":
                if not document.program_id:
                    raise ValueError(
                        "A program must be selected for degree requirements."
                    )

                records = process_pdf_courses(file_path)

                import_courses_from_pdf(
                    db=db,
                    file_path=file_path,
                    university_id=document.university_id,
                    program_id=document.program_id,
                )

                import_degree_requirements(
                    db=db,
                    records=records,
                    university_id=document.university_id,
                    program_id=document.program_id,
                )

            else:
                raise ValueError(
                    f"PDF import is not supported for document type "
                    f"'{document.document_type}'."
                )
            import_degree_requirements(
                db=db,
                records=records,
                university_id=document.university_id,
                program_id=document.program_id,
            )

        else:
            raise ValueError(
                f"No importer is available for file type "
                f"'{document.file_type}' and document type "
                f"'{document.document_type}'."
            )

        document.approval_status = "approved"

        db.commit()
        db.refresh(document)

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"Document approval failed: {str(exc)}",
        )

    return {
        "message": "Document approved successfully.",
        "document": {
            "id": document.id,
            "filename": document.filename,
            "processing_status": document.processing_status,
            "approval_status": document.approval_status,
            "university_id": document.university_id,
            "program_id": document.program_id,
        },
    }
