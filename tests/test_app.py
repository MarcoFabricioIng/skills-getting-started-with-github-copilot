import copy
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app, follow_redirects=False)
original_activities = copy.deepcopy(activities)


def reset_activities():
    activities.clear()
    activities.update(copy.deepcopy(original_activities))


def test_root():
    reset_activities()
    response = client.get("/")
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities():
    reset_activities()
    response = client.get("/activities")
    assert response.status_code == 200
    assert response.json() == activities


def test_signup_success():
    reset_activities()
    response = client.post("/activities/Chess Club/signup", params={"email": "newstudent@example.com"})
    assert response.status_code == 200
    assert response.json()["message"] == "Signed up newstudent@example.com for Chess Club"
    assert "newstudent@example.com" in activities["Chess Club"]["participants"]


def test_signup_already_signed():
    reset_activities()
    # Sign up first
    client.post("/activities/Chess Club/signup", params={"email": "existing@example.com"})
    response = client.post("/activities/Chess Club/signup", params={"email": "existing@example.com"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"


def test_signup_activity_full():
    reset_activities()
    activity = "Chess Club"
    max_p = activities[activity]["max_participants"]
    current = len(activities[activity]["participants"])
    # Add participants until full
    for i in range(current, max_p):
        client.post(f"/activities/{activity}/signup", params={"email": f"fill{i}@example.com"})
    response = client.post(f"/activities/{activity}/signup", params={"email": "overflow@example.com"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_signup_activity_not_found():
    reset_activities()
    response = client.post("/activities/Invalid Activity/signup", params={"email": "test@example.com"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_success():
    reset_activities()
    # Sign up first
    client.post("/activities/Chess Club/signup", params={"email": "toremove@example.com"})
    response = client.post("/activities/Chess Club/unregister", params={"email": "toremove@example.com"})
    assert response.status_code == 200
    assert response.json()["message"] == "Unregistered toremove@example.com from Chess Club"
    assert "toremove@example.com" not in activities["Chess Club"]["participants"]


def test_unregister_not_signed():
    reset_activities()
    response = client.post("/activities/Chess Club/unregister", params={"email": "notsigned@example.com"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_activity_not_found():
    reset_activities()
    response = client.post("/activities/Invalid Activity/unregister", params={"email": "test@example.com"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"