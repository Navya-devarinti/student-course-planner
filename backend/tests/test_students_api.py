from app.models.user import User
from app.models.university import University
from app.models.program import Program
from app.models.course import Course
from app.models.student_profile import StudentProfile
from app.models.completed_course import CompletedCourse
from app.models.in_progress_course import InProgressCourse
from app.security import hash_password


def create_student_user(db_session, email, role="student"):
    user = User(
        full_name="Test Student",
        email=email,
        password_hash=hash_password("TestPassword123!"),
        role=role,
        is_active=True
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def create_student_university(
    db_session,
    coordinator,
    name="Student Test University",
    approval_status="approved"
):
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


def create_student_program(db_session, university, name="Computer Science"):
    program = Program(
        name=name,
        degree_type="Masters",
        total_credits=30,
        university_id=university.id
    )

    db_session.add(program)
    db_session.commit()
    db_session.refresh(program)

    return program


def create_student_course(
    db_session,
    university,
    code="CS101",
    name="Introduction to Computer Science"
):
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


def get_student_auth_headers(client, email):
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


def setup_student_environment(db_session, email):
    student = create_student_user(db_session, email)

    coordinator = create_student_user(
        db_session,
        f"coordinator_{email}",
        role="coordinator"
    )

    university = create_student_university(
        db_session,
        coordinator
    )

    program = create_student_program(
        db_session,
        university
    )

    return student, university, program


def create_student_profile(client, headers, university, program):
    return client.post(
        "/students/profile",
        headers=headers,
        json={
            "university_id": university.id,
            "program_id": program.id
        }
    )


def test_student_can_create_profile(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "studentprofile1@example.com"
    )

    headers = get_student_auth_headers(
        client,
        "studentprofile1@example.com"
    )

    response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == student.id
    assert response.json()["university_id"] == university.id
    assert response.json()["program_id"] == program.id
    assert response.json()["enrollment_status"] == "active"


def test_student_cannot_create_duplicate_profile(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "studentprofile2@example.com"
    )

    headers = get_student_auth_headers(
        client,
        "studentprofile2@example.com"
    )

    first_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    second_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_student_cannot_create_profile_for_pending_university(
    client, db_session
):
    student = create_student_user(
        db_session,
        "studentprofile3@example.com"
    )

    coordinator = create_student_user(
        db_session,
        "coordinator_pending@example.com",
        role="coordinator"
    )

    university = create_student_university(
        db_session,
        coordinator,
        approval_status="pending"
    )

    program = create_student_program(db_session, university)

    headers = get_student_auth_headers(
        client,
        "studentprofile3@example.com"
    )

    response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert response.status_code == 404


def test_student_cannot_select_program_from_another_university(
    client, db_session
):
    student = create_student_user(
        db_session,
        "studentprofile4@example.com"
    )

    coordinator = create_student_user(
        db_session,
        "coordinator_programs@example.com",
        role="coordinator"
    )

    university_one = create_student_university(
        db_session,
        coordinator,
        name="University One"
    )

    university_two = create_student_university(
        db_session,
        coordinator,
        name="University Two"
    )

    program = create_student_program(
        db_session,
        university_two
    )

    headers = get_student_auth_headers(
        client,
        "studentprofile4@example.com"
    )

    response = create_student_profile(
        client,
        headers,
        university_one,
        program
    )

    assert response.status_code == 404


def test_student_can_get_own_profile(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "studentprofile5@example.com"
    )

    headers = get_student_auth_headers(
        client,
        "studentprofile5@example.com"
    )

    create_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert create_response.status_code == 200

    response = client.get(
        "/students/profile",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == student.id
    assert response.json()["university_id"] == university.id
    assert response.json()["program_id"] == program.id


def test_student_get_profile_returns_404_when_profile_missing(
    client, db_session
):
    create_student_user(
        db_session,
        "studentprofile6@example.com"
    )

    headers = get_student_auth_headers(
        client,
        "studentprofile6@example.com"
    )

    response = client.get(
        "/students/profile",
        headers=headers
    )

    assert response.status_code == 404


def test_student_can_add_completed_course(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "completedcourse1@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "completedcourse1@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    response = client.post(
        "/students/completed-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "grade": "A",
            "semester": "Fall",
            "academic_year": 2025
        }
    )

    assert response.status_code == 200
    assert response.json()["course_id"] == course.id
    assert response.json()["course_code"] == course.code
    assert response.json()["course_name"] == course.name
    assert response.json()["credits"] == course.credits
    assert response.json()["grade"] == "A"


def test_completed_course_requires_student_profile(
    client, db_session
):
    student, university, program = setup_student_environment(
        db_session,
        "completedcourse2@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "completedcourse2@example.com"
    )

    response = client.post(
        "/students/completed-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "grade": "B"
        }
    )

    assert response.status_code == 404


def test_student_cannot_add_course_from_another_university(
    client, db_session
):
    student, university, program = setup_student_environment(
        db_session,
        "completedcourse3@example.com"
    )

    other_university = create_student_university(
        db_session,
        create_student_user(
            db_session,
            "coordinator_other_university@example.com",
            role="coordinator"
        ),
        name="Other University"
    )

    other_course = create_student_course(
        db_session,
        other_university,
        code="CS201",
        name="Other University Course"
    )

    headers = get_student_auth_headers(
        client,
        "completedcourse3@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    response = client.post(
        "/students/completed-courses",
        headers=headers,
        json={
            "course_id": other_course.id,
            "grade": "A"
        }
    )

    assert response.status_code == 404


def test_student_cannot_add_duplicate_completed_course(
    client, db_session
):
    student, university, program = setup_student_environment(
        db_session,
        "completedcourse4@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "completedcourse4@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    course_data = {
        "course_id": course.id,
        "grade": "A",
        "semester": "Fall",
        "academic_year": 2025
    }

    first_response = client.post(
        "/students/completed-courses",
        headers=headers,
        json=course_data
    )

    second_response = client.post(
        "/students/completed-courses",
        headers=headers,
        json=course_data
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_student_can_list_completed_courses(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "completedcourse5@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "completedcourse5@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    add_response = client.post(
        "/students/completed-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "grade": "A",
            "semester": "Fall",
            "academic_year": 2025
        }
    )

    assert add_response.status_code == 200

    response = client.get(
        "/students/completed-courses",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["course_code"] == course.code


def test_student_can_add_in_progress_course(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "inprogresscourse1@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "inprogresscourse1@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    response = client.post(
        "/students/in-progress-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "semester": "Spring",
            "academic_year": 2026
        }
    )

    assert response.status_code == 200
    assert response.json()["course_id"] == course.id
    assert response.json()["course_code"] == course.code
    assert response.json()["semester"] == "Spring"
    assert response.json()["academic_year"] == 2026


def test_in_progress_course_requires_student_profile(
    client, db_session
):
    student, university, program = setup_student_environment(
        db_session,
        "inprogresscourse2@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "inprogresscourse2@example.com"
    )

    response = client.post(
        "/students/in-progress-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "semester": "Spring",
            "academic_year": 2026
        }
    )

    assert response.status_code == 404


def test_student_cannot_add_completed_course_as_in_progress(
    client, db_session
):
    student, university, program = setup_student_environment(
        db_session,
        "inprogresscourse3@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "inprogresscourse3@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    completed_response = client.post(
        "/students/completed-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "grade": "A"
        }
    )

    assert completed_response.status_code == 200

    response = client.post(
        "/students/in-progress-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "semester": "Spring",
            "academic_year": 2026
        }
    )

    assert response.status_code == 400


def test_student_cannot_add_duplicate_in_progress_course(
    client, db_session
):
    student, university, program = setup_student_environment(
        db_session,
        "inprogresscourse4@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "inprogresscourse4@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    course_data = {
        "course_id": course.id,
        "semester": "Spring",
        "academic_year": 2026
    }

    first_response = client.post(
        "/students/in-progress-courses",
        headers=headers,
        json=course_data
    )

    second_response = client.post(
        "/students/in-progress-courses",
        headers=headers,
        json=course_data
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_student_can_list_in_progress_courses(client, db_session):
    student, university, program = setup_student_environment(
        db_session,
        "inprogresscourse5@example.com"
    )

    course = create_student_course(db_session, university)

    headers = get_student_auth_headers(
        client,
        "inprogresscourse5@example.com"
    )

    profile_response = create_student_profile(
        client,
        headers,
        university,
        program
    )

    assert profile_response.status_code == 200

    add_response = client.post(
        "/students/in-progress-courses",
        headers=headers,
        json={
            "course_id": course.id,
            "semester": "Spring",
            "academic_year": 2026
        }
    )

    assert add_response.status_code == 200

    response = client.get(
        "/students/in-progress-courses",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["course_code"] == course.code
