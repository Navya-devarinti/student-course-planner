
from app.models.user import User
from app.models.university import University
from app.models.course import Course
from app.models.course_offering import CourseOffering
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
        code="CS301",
        name="Software Engineering",
        credits=3,
        description="Test course",
        university_id=university.id
    )

    db_session.add(course)
    db_session.commit()
    db_session.refresh(course)

    return course


def create_offering(db_session, course):
    offering = CourseOffering(
        course_id=course.id,
        term="Fall",
        academic_year=2026,
        is_available=True
    )

    db_session.add(offering)
    db_session.commit()
    db_session.refresh(offering)

    return offering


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


def test_coordinator_can_create_course_offering(client, db_session):
    coordinator = create_user(
        db_session,
        "offeringcoord1@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)

    headers = get_auth_headers(client, "offeringcoord1@example.com")

    response = client.post(
        "/course-offerings/",
        headers=headers,
        params={
            "course_id": course.id,
            "term": "Fall",
            "academic_year": 2026
        }
    )

    assert response.status_code == 200
    assert response.json()["course_code"] == "CS301"
    assert response.json()["term"] == "Fall"
    assert response.json()["academic_year"] == 2026
    assert response.json()["is_available"] is True


def test_student_cannot_create_course_offering(client, db_session):
    student = create_user(
        db_session,
        "offeringstudent1@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "offeringcoord2@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)

    headers = get_auth_headers(client, "offeringstudent1@example.com")

    response = client.post(
        "/course-offerings/",
        headers=headers,
        params={
            "course_id": course.id,
            "term": "Spring",
            "academic_year": 2027
        }
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_course_offering(
    client, db_session
):
    coordinator = create_user(
        db_session,
        "offeringcoord3@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)

    response = client.post(
        "/course-offerings/",
        params={
            "course_id": course.id,
            "term": "Summer",
            "academic_year": 2027
        }
    )

    assert response.status_code == 401


def test_creating_offering_for_nonexistent_course_returns_404(
    client
):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Coordinator",
            "email": "offeringcoord4@example.com",
            "password": "TestPassword123!",
            "role": "coordinator"
        }
    )

    assert response.status_code == 201

    headers = get_auth_headers(client, "offeringcoord4@example.com")

    response = client.post(
        "/course-offerings/",
        headers=headers,
        params={
            "course_id": 99999,
            "term": "Fall",
            "academic_year": 2026
        }
    )

    assert response.status_code == 404


def test_duplicate_course_offering_is_rejected(client, db_session):
    coordinator = create_user(
        db_session,
        "offeringcoord5@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)

    headers = get_auth_headers(client, "offeringcoord5@example.com")

    params = {
        "course_id": course.id,
        "term": "Fall",
        "academic_year": 2026
    }

    first_response = client.post(
        "/course-offerings/",
        headers=headers,
        params=params
    )

    second_response = client.post(
        "/course-offerings/",
        headers=headers,
        params=params
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_coordinator_can_create_unavailable_offering(client, db_session):
    coordinator = create_user(
        db_session,
        "offeringcoord6@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)

    headers = get_auth_headers(client, "offeringcoord6@example.com")

    response = client.post(
        "/course-offerings/",
        headers=headers,
        params={
            "course_id": course.id,
            "term": "Spring",
            "academic_year": 2027,
            "is_available": False
        }
    )

    assert response.status_code == 200
    assert response.json()["is_available"] is False


def test_student_can_view_course_offerings(client, db_session):
    student = create_user(
        db_session,
        "offeringstudent2@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "offeringcoord7@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)
    create_offering(db_session, course)

    headers = get_auth_headers(client, "offeringstudent2@example.com")

    response = client.get(
        f"/course-offerings/course/{course.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["term"] == "Fall"


def test_coordinator_can_view_course_offerings(client, db_session):
    coordinator = create_user(
        db_session,
        "offeringcoord8@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)
    create_offering(db_session, course)

    headers = get_auth_headers(client, "offeringcoord8@example.com")

    response = client.get(
        f"/course-offerings/course/{course.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_nonexistent_course_offerings_returns_404(client, db_session):
    student = create_user(
        db_session,
        "offeringstudent3@example.com",
        "student"
    )

    headers = get_auth_headers(client, "offeringstudent3@example.com")

    response = client.get(
        "/course-offerings/course/99999",
        headers=headers
    )

    assert response.status_code == 404


def test_student_can_view_university_offerings(client, db_session):
    student = create_user(
        db_session,
        "offeringstudent4@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "offeringcoord9@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)
    create_offering(db_session, course)

    headers = get_auth_headers(client, "offeringstudent4@example.com")

    response = client.get(
        f"/course-offerings/university/{university.id}",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["course_code"] == "CS301"


def test_student_cannot_view_pending_university_offerings(
    client, db_session
):
    student = create_user(
        db_session,
        "offeringstudent5@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "offeringcoord10@example.com",
        "coordinator"
    )

    university = create_university(
        db_session,
        coordinator,
        name="Pending Offering University",
        approval_status="pending"
    )

    course = create_course(db_session, university)
    create_offering(db_session, course)

    headers = get_auth_headers(client, "offeringstudent5@example.com")

    response = client.get(
        f"/course-offerings/university/{university.id}",
        headers=headers
    )

    assert response.status_code == 403


def test_nonexistent_university_offerings_returns_404(
    client, db_session
):
    student = create_user(
        db_session,
        "offeringstudent6@example.com",
        "student"
    )

    headers = get_auth_headers(client, "offeringstudent6@example.com")

    response = client.get(
        "/course-offerings/university/99999",
        headers=headers
    )

    assert response.status_code == 404


def test_coordinator_can_update_course_offering(client, db_session):
    coordinator = create_user(
        db_session,
        "offeringcoord11@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)
    offering = create_offering(db_session, course)

    headers = get_auth_headers(client, "offeringcoord11@example.com")

    response = client.patch(
        f"/course-offerings/{offering.id}",
        headers=headers,
        params={
            "term": "Spring",
            "academic_year": 2027,
            "is_available": False
        }
    )

    assert response.status_code == 200
    assert response.json()["term"] == "Spring"
    assert response.json()["academic_year"] == 2027
    assert response.json()["is_available"] is False


def test_student_cannot_update_course_offering(client, db_session):
    student = create_user(
        db_session,
        "offeringstudent7@example.com",
        "student"
    )

    coordinator = create_user(
        db_session,
        "offeringcoord12@example.com",
        "coordinator"
    )

    university = create_university(db_session, coordinator)
    course = create_course(db_session, university)
    offering = create_offering(db_session, course)

    headers = get_auth_headers(client, "offeringstudent7@example.com")

    response = client.patch(
        f"/course-offerings/{offering.id}",
        headers=headers,
        params={
            "is_available": False
        }
    )

    assert response.status_code == 403
