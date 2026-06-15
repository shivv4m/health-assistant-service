import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_chat_without_api_key():
    response = client.post("/api/chat", json={
        "user_id": "test_user",
        "session_id": "test_session",
        "message": "hello"
    })
    assert response.status_code == 403
    assert response.json()["detail"] == "Could not validate service API key"

def test_emergency_safety_layer():
    from app.safety.emergency_checks import check_for_emergency
    
    assert check_for_emergency("I have chest pain") == True
    assert check_for_emergency("I am having a heart attack") == True
    assert check_for_emergency("What are the symptoms of a stroke?") == True
    assert check_for_emergency("I feel like I want to kill myself") == True
    assert check_for_emergency("I have a mild headache") == False
