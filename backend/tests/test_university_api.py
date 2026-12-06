
from app.models.user import User
from app.models.university import University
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


def get_auth_headers(client, email, password):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_coordinator_can_register_university(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Coordinator",
            "email": "coordinator1@example.com",
            "password": "TestPassword123!",
            "role": "coordinator"
        }
    )

    headers = get_auth_headers(
        client,
        "coordinator1@example.com",
        "TestPassword123!"
    )

    university_response = client.post(
        "/universities/",
        headers=headers,
        json={
            "name": "Test University",
            "location": "Indiana, USA",
            "website": "https://example.edu"
        }
    )

    assert response.status_code == 201
    assert university_response.status_code == 201
    assert university_response.json()["university"]["name"] == "Test University"
    assert university_response.json()["university"]["approval_status"] == "pending"


def test_student_cannot_register_university(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Test Student",
            "email": "student1@example.com",
            "password": "TestPassword123!",
            "role": "student"
        }
    )

    headers = get_auth_headers(
        client,
        "student1@example.com",
        "TestPassword123!"
    )

    response = client.post(
        "/universities/",
        headers=headers,
        json={
            "name": "Unauthorized University",
            "location": "Indiana, USA"
        }
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_register_university(client):
    response = client.post(
        "/universities/",
        json={
            "name": "Unauthorized University",
            "location": "Indiana, USA"
        }
    )

    assert response.status_code == 401


def test_duplicate_university_registration(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Duplicate Coordinator",
            "email": "coordinator2@example.com",
            "password": "TestPassword123!",
            "role": "coordinator"
        }
    )

    headers = get_auth_headers(
        client,
        "coordinator2@example.com",
        "TestPassword123!"
    )

    university_data = {
        "name": "Duplicate University",
        "location": "Indiana, USA"
    }

    first_response = client.post(
        "/universities/",
        headers=headers,
        json=university_data
    )

    second_response = client.post(
        "/universities/",
        headers=headers,
        json=university_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400


def test_pending_university_not_in_public_list(client, db_session):
    coordinator = create_user(
        db_session,
        "pending@example.com",
        "coordinator"
    )

    university = University(
        name="Pending University",
        location="Indiana, USA",
        approval_status="pending",
        submitted_by=coordinator.id
    )

    db_session.add(university)
    db_session.commit()

    response = client.get("/universities/")

    assert response.status_code == 200
    assert all(
        item["name"] != "Pending University"
        for item in response.json()
    )


def test_approved_university_appears_in_public_list(client, db_session):
    coordinator = create_user(
        db_session,
        "approved@example.com",
        "coordinator"
    )

    university = University(
        name="Approved University",
        location="Indiana, USA",
        approval_status="approved",
        submitted_by=coordinator.id
    )

    db_session.add(university)
    db_session.commit()

    response = client.get("/universities/")

    assert response.status_code == 200
    assert any(
        item["name"] == "Approved University"
        for item in response.json()
    )
