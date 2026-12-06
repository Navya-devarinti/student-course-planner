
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
def test_coordinator_can_see_registered_university(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Assigned Coordinator",
            "email": "assigned@example.com",
            "password": "TestPassword123!",
            "role": "coordinator"
        }
    )

    headers = get_auth_headers(
        client,
        "assigned@example.com",
        "TestPassword123!"
    )

    registration_response = client.post(
        "/universities/",
        headers=headers,
        json={
            "name": "Assigned University",
            "location": "Indiana, USA"
        }
    )

    assert registration_response.status_code == 201

    response = client.get(
        "/coordinator/universities",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        university["name"] == "Assigned University"
        and university["approval_status"] == "pending"
        for university in response.json()
    )


def test_platform_admin_can_view_pending_universities(client, db_session):
    admin = create_user(db_session, "admin_view@example.com", "platform_admin")
    coordinator = create_user(db_session, "submit_view@example.com", "coordinator")

    university = University(
        name="Pending Admin Test University",
        location="Indiana, USA",
        approval_status="pending",
        submitted_by=coordinator.id
    )
    db_session.add(university)
    db_session.commit()

    headers = get_auth_headers(client, admin.email, "TestPassword123!")

    response = client.get(
        "/admin/universities/pending",
        headers=headers
    )

    assert response.status_code == 200
    assert any(
        item["name"] == "Pending Admin Test University"
        for item in response.json()
    )


def test_platform_admin_can_approve_university(client, db_session):
    admin = create_user(db_session, "admin_approve@example.com", "platform_admin")
    coordinator = create_user(db_session, "submit_approve@example.com", "coordinator")

    university = University(
        name="University To Approve",
        location="Indiana, USA",
        approval_status="pending",
        submitted_by=coordinator.id
    )
    db_session.add(university)
    db_session.commit()
    db_session.refresh(university)

    headers = get_auth_headers(client, admin.email, "TestPassword123!")

    response = client.put(
        f"/admin/universities/{university.id}/approve",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["university"]["approval_status"] == "approved"
    assert response.json()["university"]["reviewed_by"] == admin.id


def test_platform_admin_can_reject_university(client, db_session):
    admin = create_user(db_session, "admin_reject@example.com", "platform_admin")
    coordinator = create_user(db_session, "submit_reject@example.com", "coordinator")

    university = University(
        name="University To Reject",
        location="Indiana, USA",
        approval_status="pending",
        submitted_by=coordinator.id
    )
    db_session.add(university)
    db_session.commit()
    db_session.refresh(university)

    headers = get_auth_headers(client, admin.email, "TestPassword123!")

    response = client.put(
        f"/admin/universities/{university.id}/reject",
        headers=headers,
        json={"rejection_reason": "Missing required documents"}
    )

    assert response.status_code == 200
    assert response.json()["university"]["approval_status"] == "rejected"
    assert response.json()["university"]["rejection_reason"] == "Missing required documents"
    assert response.json()["university"]["reviewed_by"] == admin.id


def test_coordinator_cannot_approve_or_reject_university(client, db_session):
    coordinator = create_user(
        db_session,
        "not_admin@example.com",
        "coordinator"
    )
    submitter = create_user(
        db_session,
        "submit_forbidden@example.com",
        "coordinator"
    )

    university = University(
        name="Protected University",
        location="Indiana, USA",
        approval_status="pending",
        submitted_by=submitter.id
    )
    db_session.add(university)
    db_session.commit()
    db_session.refresh(university)

    headers = get_auth_headers(
        client,
        coordinator.email,
        "TestPassword123!"
    )

    approve_response = client.put(
        f"/admin/universities/{university.id}/approve",
        headers=headers
    )

    reject_response = client.put(
        f"/admin/universities/{university.id}/reject",
        headers=headers,
        json={"rejection_reason": "Not authorized"}
    )

    assert approve_response.status_code == 403
    assert reject_response.status_code == 403


def test_already_reviewed_university_cannot_be_reviewed_again(client, db_session):
    admin = create_user(
        db_session,
        "admin_second_review@example.com",
        "platform_admin"
    )
    coordinator = create_user(
        db_session,
        "submit_second_review@example.com",
        "coordinator"
    )

    university = University(
        name="Already Approved University",
        location="Indiana, USA",
        approval_status="approved",
        submitted_by=coordinator.id
    )
    db_session.add(university)
    db_session.commit()
    db_session.refresh(university)

    headers = get_auth_headers(
        client,
        admin.email,
        "TestPassword123!"
    )

    approve_response = client.put(
        f"/admin/universities/{university.id}/approve",
        headers=headers
    )

    reject_response = client.put(
        f"/admin/universities/{university.id}/reject",
        headers=headers,
        json={"rejection_reason": "Trying to review again"}
    )

    assert approve_response.status_code == 400
    assert reject_response.status_code == 400
