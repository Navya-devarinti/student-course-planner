
from app.models.user import User
from app.security import hash_password


def test_student_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Student",
            "email": "student@example.com",
            "password": "Student123!",
            "role": "student"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "student@example.com"
    assert response.json()["role"] == "student"
    assert "access_token" in response.json()


def test_coordinator_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Coordinator",
            "email": "coordinator@example.com",
            "password": "Coordinator123!",
            "role": "coordinator"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "coordinator"


def test_duplicate_email_registration(client):
    user_data = {
        "full_name": "Test Student",
        "email": "duplicate@example.com",
        "password": "Student123!",
        "role": "student"
    }

    first_response = client.post(
        "/auth/register",
        json=user_data
    )

    second_response = client.post(
        "/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400


def test_invalid_email_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Student",
            "email": "invalid-email",
            "password": "Student123!",
            "role": "student"
        }
    )

    assert response.status_code == 422


def test_successful_login(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Login Student",
            "email": "login@example.com",
            "password": "Student123!",
            "role": "student"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "Student123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_with_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Wrong Password Student",
            "email": "wrong@example.com",
            "password": "Student123!",
            "role": "student"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "wrong@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_login_inactive_account(client, db_session):
    user = User(
        full_name="Inactive Student",
        email="inactive@example.com",
        password_hash=hash_password("Student123!"),
        role="student",
        is_active=False
    )

    db_session.add(user)
    db_session.commit()

    response = client.post(
        "/auth/login",
        json={
            "email": "inactive@example.com",
            "password": "Student123!"
        }
    )

    assert response.status_code == 403
