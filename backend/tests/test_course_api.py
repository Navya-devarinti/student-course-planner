
from app.models.user import User
from app.models.university import University
from app.models.course import Course
from app.models.program import Program
from app.security import hash_password


def create_user(db_session, email, role):
    user = User(
        full_name="Test User",
        email=email,
        password_hash=hash_password("TestPassword123!"),
        role=role,
        is_active=True
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def create_university(db_session, coordinator, name="Test University",
                      approval_status="approved"):
    university = University(
        name=name,
        location="Indiana, USA",
        approval_status=approval_status,
        submitted_by=coordinator.id
    )

    university.coordinators.append(coordinator)

    db_session.add(university)
    db_session.commit()
    db_session.refresh(university)

    return university


def create_course(db_session, university):
    course = Course(
        code="CS101",
        name="Introduction to Computer Science",
        credits=3,
        description="Introduction to programming",
        university_id=university.id
    )

    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    return course


def create_program(db_session, university):
    program = Program(
        name="Computer Science",
        degree_type="Masters",
        total_credits=30,
        university_id=university.id
    )

    db_session.add(program)
    db_session.commit()
    db_session.refresh(program)

    return program


def get_auth_headers(client, email):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_coordinator_can_create_course(client, db_session):
    coordinator = create_user(
        db_session,
        "coursecoord1@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    headers = get_auth_headers(client, "coursecoord1@example.com")

    response = client.post(
        "/courses/",
        headers=headers,
        json={
            "code": "CS101",
            "name": "Introduction to Computer Science",
            "credits": 3,
            "description": "Introduction to programming",
            "university_id": university.id
        }
    )

    assert response.status_code == 201

    saved_course = db_session.query(Course).filter_by(
        code="CS101",
        university_id=university.id
    ).first()

    assert saved_course is not None
    assert saved_course.name == "Introduction to Computer Science"


def test_student_cannot_create_course(client, db_session):
    student = create_user(
        db_session,
        "coursestudent1@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "coursecoord2@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    headers = get_auth_headers(client, "coursestudent1@example.com")

    response = client.post(
        "/courses/",
        headers=headers,
        json={
            "code": "CS102",
            "name": "Data Structures",
            "credits": 3,
            "university_id": university.id
        }
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_course(client, db_session):
    coordinator = create_user(
        db_session,
        "coursecoord3@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    response = client.post(
        "/courses/",
        json={
            "code": "CS103",
            "name": "Database Systems",
            "credits": 3,
            "university_id": university.id
        }
    )

    assert response.status_code == 401


def test_duplicate_course_code_is_rejected(client, db_session):
    coordinator = create_user(
        db_session,
        "coursecoord4@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    headers = get_auth_headers(client, "coursecoord4@example.com")

    course_data = {
        "code": "CS104",
        "name": "Operating Systems",
        "credits": 3,
        "university_id": university.id
    }

    first_response = client.post(
        "/courses/",
        headers=headers,
        json=course_data
    )

    second_response = client.post(
        "/courses/",
        headers=headers,
        json=course_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400


def test_course_cannot_be_created_for_pending_university(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "coursecoord5@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        coordinator,
        name="Pending Course University",
        approval_status="pending"
    )

    headers = get_auth_headers(client, "coursecoord5@example.com")

    response = client.post(
        "/courses/",
        headers=headers,
        json={
            "code": "CS105",
            "name": "Computer Networks",
            "credits": 3,
            "university_id": university.id
        }
    )

    assert response.status_code == 400


def test_unassigned_coordinator_cannot_create_course(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "coursecoord6@example.com",
        "coordinator"
    )

    university_owner = create_user(
        db_session,
        "courseowner@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        university_owner,
        name="Another University"
    )

    headers = get_auth_headers(client, "coursecoord6@example.com")

    response = client.post(
        "/courses/",
        headers=headers,
        json={
            "code": "CS106",
            "name": "Software Engineering",
            "credits": 3,
            "university_id": university.id
        }
    )

    assert response.status_code == 403


def test_courses_can_be_listed_by_university(client, db_session):
    coordinator = create_user(
        db_session,
        "coursecoord7@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    create_course(db_session, university)

    headers = get_auth_headers(client, "coursecoord7@example.com")

    response = client.get(
        f"/courses/university/{university.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        course["code"] == "CS101"
        for course in response.json()
    )


def test_coordinator_can_assign_course_to_program(client, db_session):
    coordinator = create_user(
        db_session,
        "coursecoord8@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(db_session, university)
    program = create_program(db_session, university)

    headers = get_auth_headers(client, "coursecoord8@example.com")

    response = client.post(
        f"/courses/{course.id}/programs/{program.id}",
        headers=headers
    )

    assert response.status_code == 200

    db_session.refresh(program)

    assert any(
        item.id == course.id
        for item in program.courses
    )


def test_course_cannot_be_assigned_to_program_from_another_university(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "coursecoord9@example.com",
        "coordinator"
    )

    university1 = create_university(
        db_session,
        coordinator,
        name="University One"
    )

    university2 = create_university(
        db_session,
        coordinator,
        name="University Two"
    )

    course = create_course(db_session, university1)
    program = create_program(db_session, university2)

    headers = get_auth_headers(client, "coursecoord9@example.com")

    response = client.post(
        f"/courses/{course.id}/programs/{program.id}",
        headers=headers
    )

    assert response.status_code == 400


def test_courses_can_be_listed_by_program(client, db_session):
    coordinator = create_user(
        db_session,
        "coursecoord10@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(db_session, university)
    program = create_program(db_session, university)

    program.courses.append(course)
    db_session.commit()

    headers = get_auth_headers(client, "coursecoord10@example.com")

    response = client.get(
        f"/courses/program/{program.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        item["code"] == "CS101"
        for item in response.json()
    )
