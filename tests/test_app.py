import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    """Restore each activity's participant list to its original state after every test."""
    original = {name: list(data["participants"]) for name, data in activities.items()}
    yield
    for name, participants in original.items():
        activities[name]["participants"] = participants


client = TestClient(app)


# ---------------------------------------------------------------------------
# GET /activities
# ---------------------------------------------------------------------------

class TestGetActivities:
    def test_returns_200(self):
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200

    def test_returns_all_activities(self):
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert
        assert "Chess Club" in data
        assert "Programming Class" in data

    def test_activity_has_expected_fields(self):
        # Act
        response = client.get("/activities")
        chess = response.json()["Chess Club"]
        
        # Assert
        assert "description" in chess
        assert "schedule" in chess
        assert "max_participants" in chess
        assert "participants" in chess


# ---------------------------------------------------------------------------
# POST /activities/{activity_name}/signup
# ---------------------------------------------------------------------------

class TestSignup:
    def test_successful_signup(self):
        # Arrange
        email = "newstudent@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert response.status_code == 200
        assert email in response.json()["message"]

    def test_participant_added_to_list(self):
        # Arrange
        email = "newstudent@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert email in activities[activity_name]["participants"]

    def test_signup_unknown_activity_returns_404(self):
        # Arrange
        email = "newstudent@mergington.edu"
        activity_name = "Unknown Activity"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert response.status_code == 404

    def test_duplicate_signup_returns_400(self):
        # Arrange
        email = "michael@mergington.edu"  # Already signed up
        activity_name = "Chess Club"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert response.status_code == 400
        assert "already" in response.json()["detail"].lower()


# ---------------------------------------------------------------------------
# DELETE /activities/{activity_name}/signup
# ---------------------------------------------------------------------------

class TestUnregister:
    def test_successful_unregister(self):
        # Arrange
        email = "michael@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert response.status_code == 200
        assert email in response.json()["message"]

    def test_participant_removed_from_list(self):
        # Arrange
        email = "michael@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert email not in activities[activity_name]["participants"]

    def test_unregister_unknown_activity_returns_404(self):
        # Arrange
        email = "michael@mergington.edu"
        activity_name = "Unknown Activity"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert response.status_code == 404

    def test_unregister_non_participant_returns_404(self):
        # Arrange
        email = "notregistered@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        
        # Assert
        assert response.status_code == 404
