from types import SimpleNamespace
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app

test_client = TestClient(app)

def test_health():
    response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def make_fake_ai_response(json_string: str):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=json_string))]
    )

@patch("main.client.chat.completions.create")
def test_analyze_valid_fix(mock_create):
    mock_create.return_value = make_fake_ai_response("""
    {
        "summary": "Added zero check.",
        "issues_found": ["Division by zero"],
        "severity": "high",
        "suggested_fix": "def divide(a, b):\\n    if b == 0:\\n        raise ValueError('Zero')\\n    return a / b"
    }
    """)

    response = test_client.post("/analyze", json={
        "language": "python",
        "code_snippet": "def divide(a, b):\n    return a / b"
    })

    data = response.json()
    assert response.status_code == 200
    assert data["syntax_verified"] is True

@patch("main.client.chat.completions.create")
def test_analyze_catches_broken_ai_syntax(mock_create):
    mock_create.return_value = make_fake_ai_response("""
    {
        "summary": "Broken fix test.",
        "issues_found": ["Bug"],
        "severity": "medium",
        "suggested_fix": "def divide(a, b)\\n    return a / b"
    }
    """)

    response = test_client.post("/analyze", json={
        "language": "python",
        "code_snippet": "def divide(a, b): return a / b"
    })

    data = response.json()
    assert response.status_code == 200
    assert data["syntax_verified"] is False
    assert "hallucination warning" in data["verification_note"]
