
from app.models.user import User
from app.models.university import University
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


def test_coordinator_can_create_program(client, db_session):
    coordinator = create_user(
        db_session,
        "programcoord1@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    headers = get_auth_headers(client, "programcoord1@example.com")

    response = client.post(
        "/programs/",
        headers=headers,
        json={
            "name": "Computer Science",
            "degree_type": "Masters",
            "total_credits": 30,
            "university_id": university.id
        }
    )

    assert response.status_code == 201
    assert response.json()["program"]["name"] == "Computer Science"
    assert response.json()["program"]["total_credits"] == 30


def test_student_cannot_create_program(client, db_session):
    student = create_user(
        db_session,
        "programstudent1@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "programcoord2@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    headers = get_auth_headers(client, "programstudent1@example.com")

    response = client.post(
        "/programs/",
        headers=headers,
        json={
            "name": "Data Science",
            "degree_type": "Masters",
            "total_credits": 30,
            "university_id": university.id
        }
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_program(client, db_session):
    coordinator = create_user(
        db_session,
        "programcoord3@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    response = client.post(
        "/programs/",
        json={
            "name": "Artificial Intelligence",
            "degree_type": "Masters",
            "total_credits": 30,
            "university_id": university.id
        }
    )

    assert response.status_code == 401


def test_program_cannot_be_created_for_pending_university(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "programcoord4@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        coordinator,
        name="Pending Program University",
        approval_status="pending"
    )

    headers = get_auth_headers(client, "programcoord4@example.com")

    response = client.post(
        "/programs/",
        headers=headers,
        json={
            "name": "Cybersecurity",
            "degree_type": "Masters",
            "total_credits": 30,
            "university_id": university.id
        }
    )

    assert response.status_code == 400


def test_unassigned_coordinator_cannot_create_program(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "programcoord5@example.com",
        "coordinator"
    )

    university_owner = create_user(
        db_session,
        "programowner@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        university_owner,
        name="Another Program University"
    )

    headers = get_auth_headers(client, "programcoord5@example.com")

    response = client.post(
        "/programs/",
        headers=headers,
        json={
            "name": "Software Engineering",
            "degree_type": "Masters",
            "total_credits": 30,
            "university_id": university.id
        }
    )

    assert response.status_code == 403


def test_program_creation_with_nonexistent_university_returns_404(
    client
):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Program Coordinator",
            "email": "programcoord6@example.com",
            "password": "TestPassword123!",
            "role": "coordinator"
        }
    )

    assert response.status_code == 201

    headers = get_auth_headers(client, "programcoord6@example.com")

    response = client.post(
        "/programs/",
        headers=headers,
        json={
            "name": "Information Technology",
            "degree_type": "Masters",
            "total_credits": 30,
            "university_id": 99999
        }
    )

    assert response.status_code == 404


def test_programs_can_be_listed_by_university(client, db_session):
    coordinator = create_user(
        db_session,
        "programcoord7@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    create_program(db_session, university)

    headers = get_auth_headers(client, "programcoord7@example.com")

    response = client.get(
        f"/programs/university/{university.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        item["name"] == "Computer Science"
        for item in response.json()
    )


def test_student_cannot_view_programs_from_pending_university(
    client, db_session
):
    student = create_user(
        db_session,
        "programstudent2@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "programcoord8@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        coordinator,
        name="Pending View University",
        approval_status="pending"
    )

    create_program(db_session, university)

    headers = get_auth_headers(client, "programstudent2@example.com")

    response = client.get(
        f"/programs/university/{university.id}",
        headers=headers
    )

    assert response.status_code == 403


def test_program_details_can_be_retrieved(client, db_session):
    coordinator = create_user(
        db_session,
        "programcoord9@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    program = create_program(db_session, university)

    headers = get_auth_headers(client, "programcoord9@example.com")

    response = client.get(
        f"/programs/{program.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Computer Science"
    assert response.json()["degree_type"] == "Masters"
    assert response.json()["university_id"] == university.id


def test_nonexistent_program_returns_404(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Program Coordinator",
            "email": "programcoord10@example.com",
            "password": "TestPassword123!",
            "role": "coordinator"
        }
    )

    assert response.status_code == 201

    headers = get_auth_headers(client, "programcoord10@example.com")

    response = client.get(
        "/programs/99999",
        headers=headers
    )

    assert response.status_code == 404
