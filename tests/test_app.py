import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def api_client(monkeypatch):
    test_activities = {
        "Chess Club": {
            "description": "Learn chess",
            "schedule": "Fridays",
            "max_participants": 2,
            "participants": ["existing@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)

    with TestClient(app_module.app) as client:
        yield client


def test_get_activities_returns_activity_data(api_client):
    # Arrange
    expected_activities = {
        "Chess Club": {
            "description": "Learn chess",
            "schedule": "Fridays",
            "max_participants": 2,
            "participants": ["existing@example.com"],
        }
    }

    # Act
    response = api_client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_root_redirects_to_static_ui(api_client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = api_client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


def test_signup_adds_participant(api_client):
    # Arrange
    activity_name = "Chess Club"
    email = "new@example.com"

    # Act
    response = api_client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    activities_response = api_client.get("/activities")
    assert email in activities_response.json()[activity_name]["participants"]


def test_signup_rejects_duplicate_participant(api_client):
    # Arrange
    activity_name = "Chess Club"
    email = "existing@example.com"

    # Act
    response = api_client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student already signed up for this activity"
    }
    activities_response = api_client.get("/activities")
    assert activities_response.json()[activity_name]["participants"] == [email]


def test_signup_returns_not_found_for_unknown_activity(api_client):
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = api_client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "new@example.com"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_removes_participant(api_client):
    # Arrange
    activity_name = "Chess Club"
    email = "existing@example.com"

    # Act
    response = api_client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Removed {email} from {activity_name}"}
    activities_response = api_client.get("/activities")
    assert activities_response.json()[activity_name]["participants"] == []


def test_unregister_returns_not_found_for_unregistered_participant(api_client):
    # Arrange
    activity_name = "Chess Club"
    email = "missing@example.com"

    # Act
    response = api_client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }


def test_unregister_returns_not_found_for_unknown_activity(api_client):
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = api_client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": "existing@example.com"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
