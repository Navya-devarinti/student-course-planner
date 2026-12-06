
from app.models.user import User
from app.models.university import University
from app.models.course import Course
from app.models.prerequisite import Prerequisite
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


def create_course(db_session, university, code, name):
    course = Course(
        code=code,
        name=name,
        credits=3,
        description="Test course",
        university_id=university.id
    )

    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    return course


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


def test_coordinator_can_create_prerequisite(client, db_session):
    coordinator = create_user(
        db_session,
        "prereqcoord1@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS201", "Data Structures"
    )

    required_course = create_course(
        db_session, university, "CS101", "Programming Basics"
    )

    headers = get_auth_headers(client, "prereqcoord1@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": required_course.id,
            "minimum_grade": "B"
        }
    )

    assert response.status_code == 201
    assert response.json()["prerequisite"]["course_id"] == course.id
    assert response.json()["prerequisite"]["required_course_id"] == required_course.id
    assert response.json()["prerequisite"]["minimum_grade"] == "B"


def test_student_cannot_create_prerequisite(client, db_session):
    student = create_user(
        db_session,
        "prereqstudent1@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "prereqcoord2@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS202", "Algorithms"
    )

    required_course = create_course(
        db_session, university, "CS102", "Programming"
    )

    headers = get_auth_headers(client, "prereqstudent1@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": required_course.id
        }
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_prerequisite(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "prereqcoord3@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS203", "Operating Systems"
    )

    required_course = create_course(
        db_session, university, "CS103", "Computer Basics"
    )

    response = client.post(
        "/prerequisites/",
        json={
            "course_id": course.id,
            "required_course_id": required_course.id
        }
    )

    assert response.status_code == 401


def test_nonexistent_course_returns_404(client, db_session):
    coordinator = create_user(
        db_session,
        "prereqcoord4@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    required_course = create_course(
        db_session, university, "CS104", "Programming"
    )

    headers = get_auth_headers(client, "prereqcoord4@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": 99999,
            "required_course_id": required_course.id
        }
    )

    assert response.status_code == 404


def test_nonexistent_required_course_returns_404(client, db_session):
    coordinator = create_user(
        db_session,
        "prereqcoord5@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS205", "Database Systems"
    )

    headers = get_auth_headers(client, "prereqcoord5@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": 99999
        }
    )

    assert response.status_code == 404


def test_course_cannot_be_its_own_prerequisite(client, db_session):
    coordinator = create_user(
        db_session,
        "prereqcoord6@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS206", "Software Engineering"
    )

    headers = get_auth_headers(client, "prereqcoord6@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": course.id
        }
    )

    assert response.status_code == 400


def test_courses_from_different_universities_cannot_be_prerequisites(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "prereqcoord7@example.com",
        "coordinator"
    )

    university1 = create_university(
        db_session, coordinator, name="University One"
    )

    university2 = create_university(
        db_session, coordinator, name="University Two"
    )

    course = create_course(
        db_session, university1, "CS207", "Machine Learning"
    )

    required_course = create_course(
        db_session, university2, "CS107", "Statistics"
    )

    headers = get_auth_headers(client, "prereqcoord7@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": required_course.id
        }
    )

    assert response.status_code == 400


def test_prerequisite_cannot_be_created_for_pending_university(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "prereqcoord8@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        coordinator,
        name="Pending Prerequisite University",
        approval_status="pending"
    )

    course = create_course(
        db_session, university, "CS208", "Advanced Programming"
    )

    required_course = create_course(
        db_session, university, "CS108", "Basic Programming"
    )

    headers = get_auth_headers(client, "prereqcoord8@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": required_course.id
        }
    )

    assert response.status_code == 400


def test_unassigned_coordinator_cannot_create_prerequisite(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "prereqcoord9@example.com",
        "coordinator"
    )

    university_owner = create_user(
        db_session,
        "prereqowner@example.com",
        "coordinator"
    )

    university = create_university(
        db_session, university_owner, name="Another University"
    )

    course = create_course(
        db_session, university, "CS209", "Cloud Computing"
    )

    required_course = create_course(
        db_session, university, "CS109", "Networking"
    )

    headers = get_auth_headers(client, "prereqcoord9@example.com")

    response = client.post(
        "/prerequisites/",
        headers=headers,
        json={
            "course_id": course.id,
            "required_course_id": required_course.id
        }
    )

    assert response.status_code == 403


def test_duplicate_prerequisite_is_rejected(client, db_session):
    coordinator = create_user(
        db_session,
        "prereqcoord10@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS210", "Artificial Intelligence"
    )

    required_course = create_course(
        db_session, university, "CS110", "Mathematics"
    )

    headers = get_auth_headers(client, "prereqcoord10@example.com")

    prerequisite_data = {
        "course_id": course.id,
        "required_course_id": required_course.id,
        "minimum_grade": "B"
    }

    first_response = client.post(
        "/prerequisites/",
        headers=headers,
        json=prerequisite_data
    )

    second_response = client.post(
        "/prerequisites/",
        headers=headers,
        json=prerequisite_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400


def test_prerequisites_can_be_retrieved_for_course(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "prereqcoord11@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)

    course = create_course(
        db_session, university, "CS211", "Advanced Algorithms"
    )

    required_course = create_course(
        db_session, university, "CS111", "Algorithms"
    )

    db_session.add(
        Prerequisite(
            course_id=course.id,
            required_course_id=required_course.id,
            minimum_grade="B"
        )
    )

    db_session.commit()

    headers = get_auth_headers(client, "prereqcoord11@example.com")

    response = client.get(
        f"/prerequisites/course/{course.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["required_course_code"] == "CS111"
    assert response.json()[0]["minimum_grade"] == "B"


def test_student_cannot_view_prerequisites_from_pending_university(
    client, db_session
):
    student = create_user(
        db_session,
        "prereqstudent2@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "prereqcoord12@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        coordinator,
        name="Pending View Prerequisite University",
        approval_status="pending"
    )

    course = create_course(
        db_session, university, "CS212", "Advanced Databases"
    )

    headers = get_auth_headers(client, "prereqstudent2@example.com")

    response = client.get(
        f"/prerequisites/course/{course.id}",
        headers=headers
    )

    assert response.status_code == 403


def test_nonexistent_course_prerequisites_returns_404(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Student",
            "email": "prereqstudent3@example.com",
            "password": "TestPassword123!",
            "role": "student"
        }
    )

    assert response.status_code == 201

    headers = get_auth_headers(client, "prereqstudent3@example.com")

    response = client.get(
        "/prerequisites/course/99999",
        headers=headers
    )

    assert response.status_code == 404
